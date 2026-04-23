from pydantic import BaseModel


class MQConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str

    @property
    def url(self) -> str:
        return f"payment://{self.user}:{self.password}@{self.host}:{self.port}/"



