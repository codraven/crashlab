import pytest
from app.verification import evaluate

@pytest.mark.parametrize('actual,expected,operator,verdict', [(0,0,'eq','passed'),(2,0,'eq','failed'),(-1,0,'ge','failed'),(1,0,'ge','passed'),(None,0,'ge','inconclusive'),(True,1,'eq','failed'),(float('nan'),0,'ge','inconclusive'),(1,1,'unknown','inconclusive')])
def test_scalar_contract(actual, expected, operator, verdict):
    assert evaluate(actual, expected, operator).verdict == verdict
