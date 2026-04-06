from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from mespprc_lrsp import Route


@dataclass(slots=True, frozen=True)
class MasterDuals:
    coverage_duals: Dict[int, float]
    facility_capacity_duals: Dict[int, float]
    facility_linking_duals: Dict[int, float]
    required_assignment_duals: Dict[tuple[int, int], float]
    forbidden_assignment_duals: Dict[tuple[int, int], float]


@dataclass(slots=True)
class LRSPPairingColumn:
    """
    Pairing column used in the restricted master problem.

    A column corresponds to one feasible vehicle pairing for one facility. It is the
    master-level object produced by the facility-specific pricing engine.
    """

    column_id: int
    facility_id: int
    covered_customers: Tuple[int, ...]
    pairing_cost: float
    reduced_cost: float
    total_demand: float
    total_duty_time: float
    total_route_time: float
    route_count: int
    constituent_routes: Tuple[Route, ...]
    pricing_engine: str
    source_iteration: int | None = None
    metadata: Dict[str, float | int | str] = field(default_factory=dict)

    def signature(self) -> tuple[object, ...]:
        return (
            self.facility_id,
            self.covered_customers,
            tuple(route.route_id for route in self.constituent_routes),
        )

    def is_improving(self, tolerance: float = 1e-6) -> bool:
        return self.reduced_cost < -tolerance

    @property
    def covered_customer_set(self) -> set[int]:
        return set(self.covered_customers)

    @property
    def best_pairing(self) -> List[Route]:
        return list(self.constituent_routes)
