from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Dict, List, Sequence, Tuple

from mespprc_lrsp import (
    Arc,
    LRSPPhase1Solver,
    LRSPPhase2DPPricingSolver,
    LRSPPhase2IPPricingSolver,
    MESPPRCInstance,
    Node,
    NodeType,
    Route,
)

from .akca_instance_generator import (
    AkcaLRSPInstance,
    LRSPCustomer,
    LRSPFacility,
    rounded_euclidean_distance,
)
from .branching_rules import NodeConstraints
from .lrsp_column import LRSPPairingColumn, MasterDuals


@dataclass(slots=True)
class PricingEngineConfig:
    phase2_method: str = "dp"
    phase1_label_limit: int | None = None
    max_columns_per_facility: int = 1
    improvement_tolerance: float = 1e-6


@dataclass(slots=True)
class FacilityPricingResult:
    facility_id: int
    phase2_method: str
    phase1_time: float
    phase2_time: float
    total_time: float
    route_count: int
    negative_route_count: int
    generated_columns: List[LRSPPairingColumn]
    best_reduced_cost: float | None
    has_improving_pairing: bool
    phase1_status: str
    phase2_status: str
    diagnostic_note: str


@dataclass(slots=True)
class _PricingBuildContext:
    pricing_instance: MESPPRCInstance
    source_node: int
    sink_node: int
    customer_by_id: Dict[int, LRSPCustomer]
    base_arc_costs: Dict[tuple[int, int], float]


def build_facility_pricing_instance(
    instance: AkcaLRSPInstance,
    facility: LRSPFacility,
    duals: MasterDuals,
    *,
    node_constraints: NodeConstraints | None = None,
) -> _PricingBuildContext:
    """
    Build the single-facility pricing graph passed to `mespprc_lrsp`.

    The graph is created per facility. Arc costs are the dual-adjusted reduced costs:
    travel cost minus the customer-coverage dual and minus the facility-capacity dual
    contribution for the customer entered by the arc.
    """

    node_constraints = node_constraints or NodeConstraints.root()
    customer_by_id = instance.customer_by_id()
    source_node = 0
    allowed_customers = [
        customer
        for customer in instance.customers
        if node_constraints.is_customer_allowed_at_facility(
            customer.customer_id,
            facility.facility_id,
        )
    ]
    if not allowed_customers:
        allowed_customers = []
    allowed_customer_ids = [customer.customer_id for customer in allowed_customers]
    sink_node = (max(customer_by_id) + 1) if customer_by_id else 1

    pricing_instance = MESPPRCInstance(
        local_limits=[instance.vehicle_capacity, instance.vehicle_time_limit],
        global_limits=[instance.vehicle_time_limit],
    )
    pricing_instance.add_node(Node(source_node, NodeType.SOURCE))
    for customer in allowed_customers:
        pricing_instance.add_node(Node(customer.customer_id, NodeType.CUSTOMER))
    pricing_instance.add_node(Node(sink_node, NodeType.SINK))

    base_arc_costs: Dict[tuple[int, int], float] = {}
    facility_capacity_dual = duals.facility_capacity_duals.get(facility.facility_id, 0.0)

    def node_coordinates(node_id: int) -> tuple[float, float]:
        if node_id == source_node or node_id == sink_node:
            return facility.x, facility.y
        customer = customer_by_id[node_id]
        return customer.x, customer.y

    def demand_increment(head: int) -> float:
        if head == sink_node:
            return 0.0
        return customer_by_id[head].demand

    def reduced_arc_cost(tail: int, head: int, base_cost: float) -> float:
        if head == sink_node:
            return base_cost
        customer = customer_by_id[head]
        return (
            base_cost
            - duals.coverage_duals.get(customer.customer_id, 0.0)
            - facility_capacity_dual * customer.demand
            - duals.required_assignment_duals.get((customer.customer_id, facility.facility_id), 0.0)
            - duals.forbidden_assignment_duals.get((customer.customer_id, facility.facility_id), 0.0)
        )

    for head in allowed_customer_ids:
        x1, y1 = node_coordinates(source_node)
        x2, y2 = node_coordinates(head)
        base_cost = instance.vehicle_operating_cost * rounded_euclidean_distance(x1, y1, x2, y2)
        base_arc_costs[(source_node, head)] = base_cost
        pricing_instance.add_arc(
            Arc(
                source_node,
                head,
                cost=reduced_arc_cost(source_node, head, base_cost),
                local_res=[demand_increment(head), base_cost],
                global_res=[base_cost],
            )
        )
        x3, y3 = node_coordinates(head)
        x4, y4 = node_coordinates(sink_node)
        base_sink_cost = instance.vehicle_operating_cost * rounded_euclidean_distance(x3, y3, x4, y4)
        base_arc_costs[(head, sink_node)] = base_sink_cost
        pricing_instance.add_arc(
            Arc(
                head,
                sink_node,
                cost=base_sink_cost,
                local_res=[0.0, base_sink_cost],
                global_res=[base_sink_cost],
            )
        )

    for tail in allowed_customer_ids:
        for head in allowed_customer_ids:
            if tail == head:
                continue
            x1, y1 = node_coordinates(tail)
            x2, y2 = node_coordinates(head)
            base_cost = instance.vehicle_operating_cost * rounded_euclidean_distance(x1, y1, x2, y2)
            base_arc_costs[(tail, head)] = base_cost
            pricing_instance.add_arc(
                Arc(
                    tail,
                    head,
                    cost=reduced_arc_cost(tail, head, base_cost),
                    local_res=[demand_increment(head), base_cost],
                    global_res=[base_cost],
                )
            )

    return _PricingBuildContext(
        pricing_instance=pricing_instance,
        source_node=source_node,
        sink_node=sink_node,
        customer_by_id=customer_by_id,
        base_arc_costs=base_arc_costs,
    )


class FacilityPricingAdapter:
    """
    Facility-specific pricing wrapper around `mespprc_lrsp`.

    This adapter turns dual prices from the LRSP restricted master problem into a
    reduced-cost facility-specific pricing graph and then delegates:
    - Phase 1 route generation to `mespprc_lrsp.phase1`
    - Phase 2 pairing generation to either `mespprc_lrsp.phase2_dp` or `phase2_ip`
    """

    def __init__(self, config: PricingEngineConfig | None = None) -> None:
        self.config = config or PricingEngineConfig()

    def solve_facility(
        self,
        instance: AkcaLRSPInstance,
        facility: LRSPFacility,
        duals: MasterDuals,
        *,
        column_id_start: int,
        iteration_index: int,
        node_constraints: NodeConstraints | None = None,
    ) -> FacilityPricingResult:
        node_constraints = node_constraints or NodeConstraints.root()
        if node_constraints.fixed_openings.get(facility.facility_id) == 0:
            return FacilityPricingResult(
                facility_id=facility.facility_id,
                phase2_method=self.config.phase2_method,
                phase1_time=0.0,
                phase2_time=0.0,
                total_time=0.0,
                route_count=0,
                negative_route_count=0,
                generated_columns=[],
                best_reduced_cost=None,
                has_improving_pairing=False,
                phase1_status="facility_closed_by_branching",
                phase2_status="not_run",
                diagnostic_note=f"facility={facility.facility_id} skipped by node constraints",
            )

        build_context = build_facility_pricing_instance(
            instance,
            facility,
            duals,
            node_constraints=node_constraints,
        )
        if len(build_context.pricing_instance.customers()) == 0:
            return FacilityPricingResult(
                facility_id=facility.facility_id,
                phase2_method=self.config.phase2_method,
                phase1_time=0.0,
                phase2_time=0.0,
                total_time=0.0,
                route_count=0,
                negative_route_count=0,
                generated_columns=[],
                best_reduced_cost=None,
                has_improving_pairing=False,
                phase1_status="no_allowed_customers",
                phase2_status="not_run",
                diagnostic_note=f"facility={facility.facility_id} has no branch-feasible customers",
            )

        phase1_start = perf_counter()
        phase1_result = LRSPPhase1Solver(
            build_context.pricing_instance,
            label_limit=self.config.phase1_label_limit,
        ).solve()
        phase1_time = perf_counter() - phase1_start

        pairing_constant = (
            instance.vehicle_fixed_cost
            - duals.facility_linking_duals.get(facility.facility_id, 0.0)
        )

        generated_columns: List[LRSPPairingColumn] = []
        best_reduced_cost: float | None = None
        phase2_status = "not_run"
        phase2_time = 0.0

        if phase1_result.negative_routes:
            phase2_start = perf_counter()
            if self.config.phase2_method == "dp":
                phase2_result = LRSPPhase2DPPricingSolver(
                    build_context.pricing_instance
                ).solve(phase1_result)
            elif self.config.phase2_method == "ip":
                phase2_result = LRSPPhase2IPPricingSolver(
                    build_context.pricing_instance
                ).solve(phase1_result)
            else:
                raise ValueError(
                    f"Unknown Phase 2 pricing method: {self.config.phase2_method}."
                )
            phase2_time = perf_counter() - phase2_start
            phase2_status = phase2_result.status

            if phase2_result.total_cost is not None:
                best_reduced_cost = phase2_result.total_cost + pairing_constant
                if best_reduced_cost < -self.config.improvement_tolerance:
                    generated_columns.append(
                        self._column_from_routes(
                            instance=instance,
                            facility=facility,
                            routes=phase2_result.selected_routes,
                            reduced_cost=best_reduced_cost,
                            column_id=column_id_start,
                            iteration_index=iteration_index,
                        )
                    )

            next_column_id = column_id_start + len(generated_columns)
            for route in sorted(phase1_result.negative_routes, key=lambda route: route.cost):
                if len(generated_columns) >= self.config.max_columns_per_facility:
                    break
                if not self._route_is_globally_feasible(route, instance):
                    continue
                singleton_reduced_cost = route.cost + pairing_constant
                if singleton_reduced_cost >= -self.config.improvement_tolerance:
                    continue
                singleton_column = self._column_from_routes(
                    instance=instance,
                    facility=facility,
                    routes=[Route.from_route_like(route, route.route_id)],
                    reduced_cost=singleton_reduced_cost,
                    column_id=next_column_id,
                    iteration_index=iteration_index,
                )
                if any(
                    existing.signature() == singleton_column.signature()
                    for existing in generated_columns
                ):
                    continue
                generated_columns.append(singleton_column)
                next_column_id += 1

        total_time = phase1_time + phase2_time
        return FacilityPricingResult(
            facility_id=facility.facility_id,
            phase2_method=self.config.phase2_method,
            phase1_time=phase1_time,
            phase2_time=phase2_time,
            total_time=total_time,
            route_count=len(phase1_result.feasible_routes),
            negative_route_count=len(phase1_result.negative_routes),
            generated_columns=generated_columns,
            best_reduced_cost=best_reduced_cost,
            has_improving_pairing=bool(generated_columns),
            phase1_status="has_negative_routes" if phase1_result.has_negative_route else "no_negative_routes",
            phase2_status=phase2_status,
            diagnostic_note=(
                f"facility={facility.facility_id}, routes={len(phase1_result.feasible_routes)}, "
                f"negative_routes={len(phase1_result.negative_routes)}, columns={len(generated_columns)}"
            ),
        )

    def _route_is_globally_feasible(
        self,
        route: Route | object,
        instance: AkcaLRSPInstance,
    ) -> bool:
        global_resources = list(getattr(route, "global_resources", []))
        return not global_resources or global_resources[0] <= instance.vehicle_time_limit

    def _column_from_routes(
        self,
        *,
        instance: AkcaLRSPInstance,
        facility: LRSPFacility,
        routes: Sequence[Route | object],
        reduced_cost: float,
        column_id: int,
        iteration_index: int,
    ) -> LRSPPairingColumn:
        normalized_routes = tuple(
            route if isinstance(route, Route) else Route.from_route_like(route, -1)
            for route in routes
        )
        covered_customers = tuple(
            sorted({customer_id for route in normalized_routes for customer_id in route.covered_customers})
        )
        customer_lookup = instance.customer_by_id()
        total_demand = sum(customer_lookup[customer_id].demand for customer_id in covered_customers)
        total_route_time = sum(self._actual_route_travel_cost(instance, facility, route) for route in normalized_routes)
        pairing_cost = instance.vehicle_fixed_cost + total_route_time

        return LRSPPairingColumn(
            column_id=column_id,
            facility_id=facility.facility_id,
            covered_customers=covered_customers,
            pairing_cost=pairing_cost,
            reduced_cost=reduced_cost,
            total_demand=total_demand,
            total_duty_time=total_route_time,
            total_route_time=total_route_time,
            route_count=len(normalized_routes),
            constituent_routes=normalized_routes,
            pricing_engine=self.config.phase2_method,
            source_iteration=iteration_index,
            metadata={
                "vehicle_fixed_cost": instance.vehicle_fixed_cost,
                "travel_cost": total_route_time,
            },
        )

    def _actual_route_travel_cost(
        self,
        instance: AkcaLRSPInstance,
        facility: LRSPFacility,
        route: Route,
    ) -> float:
        customer_lookup = instance.customer_by_id()
        sink_node = max(customer_lookup) + 1

        def coords(node_id: int) -> tuple[float, float]:
            if node_id == 0 or node_id == sink_node:
                return facility.x, facility.y
            customer = customer_lookup[node_id]
            return customer.x, customer.y

        total = 0.0
        for tail, head in zip(route.path, route.path[1:]):
            x1, y1 = coords(tail)
            x2, y2 = coords(head)
            total += instance.vehicle_operating_cost * rounded_euclidean_distance(x1, y1, x2, y2)
        return total
