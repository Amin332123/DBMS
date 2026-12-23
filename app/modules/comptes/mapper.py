from app.modules.comptes.models import Compte
from app.modules.comptes.schemas import CompteOut


def compte_to_out(compte: Compte) -> CompteOut:
    return CompteOut.model_validate(compte)