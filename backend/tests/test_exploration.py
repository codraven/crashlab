from app.exploration import Exploration, plan_exploration


def test_seeded_matrix_is_bounded_and_balanced_without_truncation():
    matrix = Exploration(
        seed=471,
        concurrency_levels=[1, 2, 1, 10],
        faults=["control", "missing_field"],
        max_scenarios=6,
    )
    plan = plan_exploration(matrix)
    assert plan == plan_exploration(matrix)
    assert len(plan) == 6
    assert {run.concurrency for run in plan} == {1, 2, 10}
    assert sum(bool(run.faults) for run in plan) == 3
    matrix.max_scenarios = 2
    assert plan_exploration(matrix) == plan[:2]
