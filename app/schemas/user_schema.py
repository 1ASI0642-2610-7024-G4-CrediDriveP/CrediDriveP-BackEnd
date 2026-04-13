from pydantic import BaseModel, EmailStr

# Para registrar
class UsuarioCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

# Para login
class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

# Para responder
class UsuarioResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True  