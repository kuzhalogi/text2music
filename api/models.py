from pydantic import BaseModel


class user_input(BaseModel):
    input_text: str
    file_name: str

class AudioRequest(BaseModel):
    input_text: str
    filename: str
    mood: str