from pydantic import BaseModel

class DailyJournal(BaseModel):
    userInput: str
    summary: str
    emotions: list[str]
    activities: list[str]
