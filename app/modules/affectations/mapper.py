from app.modules.affectations.models import Affectation
from app.modules.affectations.schemas import AffectationOut


def affectation_to_out(affectation: Affectation) -> AffectationOut:
    return AffectationOut.model_validate(affectation)