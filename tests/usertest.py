from app.modules.users.schemas import UserCreate

print(UserCreate(nom='A', prenom='B', email='a@b.ma', role='CLIENT'))