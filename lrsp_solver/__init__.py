"""
Full LRSP solver layer built around the `mespprc_lrsp` pricing engine.

This package implements a root-node branch-and-price style architecture in the spirit
of Akca's dissertation:
- Akca-style LRSP benchmark instance generation from Cordeau MDVRP references
- restricted master problem over facility-opening and pairing-selection variables
- column generation that delegates facility-specific pricing to `mespprc_lrsp`
- interchangeable Phase 2 pricing engines (`dp` or `ip`)

Typical usage:

```python
from lrsp_solver import (
    LRSPSolver,
    build_akca_style_instance,
)

instance = build_akca_style_instance("p01", "f", 25, "v1", "t1")
solver = LRSPSolver(pricing_phase2="dp")
result = solver.solve_root_node(instance)
print(result.root_lp_objective, result.integer_objective)
```
"""

from .akca_instance_generator import (
    AkcaLRSPInstance,
    AkcaLRSPInstanceSpec,
    LRSPCustomer,
    LRSPFacility,
    build_akca_style_instance,
    generate_25_customer_instances,
    generate_40_customer_instances,
    iter_akca_instance_specs,
    load_cordeau_reference_data,
    validate_akca_style_instance,
)
from .branch_and_price import (
    BranchAndPriceResult,
    BranchDecision,
    BranchNode,
    LRSPBranchAndPriceSkeleton,
)
from .branching_rules import CustomerFacilityAssignment, NodeConstraints
from .benchmark_lrsp_dp_vs_ip import (
    LRSPBenchmarkRecord,
    benchmark_default_akca_instances,
    benchmark_dp_vs_ip,
)
from .lrsp_column import LRSPPairingColumn, MasterDuals
from .lrsp_column_generation import (
    ColumnGenerationConfig,
    ColumnGenerationIteration,
    ColumnGenerationResult,
    FacilityPricingSummary,
    LRSPColumnGenerationSolver,
)
from .lrsp_master import LRSPMasterSolution, RestrictedMasterProblem
from .lrsp_solver import LRSPSolver, PricingComparisonResult
from .pricing_adapter import (
    FacilityPricingAdapter,
    FacilityPricingResult,
    PricingEngineConfig,
    build_facility_pricing_instance,
)

__all__ = [
    "AkcaLRSPInstance",
    "AkcaLRSPInstanceSpec",
    "BranchAndPriceResult",
    "BranchDecision",
    "BranchNode",
    "ColumnGenerationConfig",
    "ColumnGenerationIteration",
    "ColumnGenerationResult",
    "CustomerFacilityAssignment",
    "FacilityPricingAdapter",
    "FacilityPricingResult",
    "FacilityPricingSummary",
    "LRSPBenchmarkRecord",
    "LRSPBranchAndPriceSkeleton",
    "LRSPColumnGenerationSolver",
    "LRSPCustomer",
    "LRSPFacility",
    "LRSPMasterSolution",
    "LRSPPairingColumn",
    "LRSPSolver",
    "MasterDuals",
    "NodeConstraints",
    "PricingComparisonResult",
    "PricingEngineConfig",
    "RestrictedMasterProblem",
    "benchmark_default_akca_instances",
    "benchmark_dp_vs_ip",
    "build_akca_style_instance",
    "build_facility_pricing_instance",
    "generate_25_customer_instances",
    "generate_40_customer_instances",
    "iter_akca_instance_specs",
    "load_cordeau_reference_data",
    "validate_akca_style_instance",
]
