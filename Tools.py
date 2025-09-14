from langchain.tools import Tool, StructuredTool
from datetime import datetime
from Classes import DailyJournal

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import os.path

def save_journal_to_file(userInput: str, summary: str, emotions: list, activities: list, filename: str = "DailyJournal.txt"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    formatted_text = f"--- Daily Journal ---\nTimestamp: {timestamp}\n"
    formatted_text += f"Entry Log: {userInput}\n"
    formatted_text += f"Summary: {summary}\n"
    formatted_text += f"Mood Tags: {', '.join(emotions)}\n"
    formatted_text += f"Activities: {', '.join(activities)}\n\n"

    with open(filename, "a", encoding="utf-8") as f:
        f.write(formatted_text)

    return f"Journal saved successfully to {filename}!"

save_journal = StructuredTool(
    name ="save_journal_to_file",
    func = save_journal_to_file,
    description = "Saves structured journal entry to a text file",
    args_schema = DailyJournal
)

SCOPES = ['https://www.googleapis.com/auth/tasks']

def create_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    else:
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    service = build('tasks', 'v1', credentials=creds)
    return service

def add_task_to_google(task_detail: str, tasklist_id: str = "@default"):
    try:
        service = create_service()
        task_body = {"title": task_detail}
        task = service.tasks().insert(tasklist=tasklist_id, body=task_body).execute()
        return f"Task '{task['title']}' added to Google Tasks!"
    except HttpError as err:
        print(err)

google_task_tool = Tool(
    name="add_task_to_google",
    func=add_task_to_google,
    description="Adds a task to Google Tasks",
)

