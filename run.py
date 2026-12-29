import argparse
import json
import os

from dotenv import load_dotenv

# Useful variables I guess
parent_dir = os.path.dirname(os.path.abspath(__file__))

# Argument Parse that I want are --questions and --output
parser = argparse.ArgumentParser()

parser.add_argument("-q", "--questions", required=True, help="Pass the file path for the questions.json here")
parser.add_argument("-o", "--output", required=True, help="Pass the output path here for the answers.json")

args = parser.parse_args()

# Loading the .env variables
load_dotenv(override=False)

DATA_PATH = os.getenv("DATA_PATH")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LLM_MODEL =  os.getenv("LLM_MODEL")

# Here I am checking wether the .env file is set up properly or not
if not DATA_PATH:
    raise ValueError("DATA_PATH is not set in the environment or .env file.")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not set in the environment or .env file.")

if not LLM_MODEL:
    LLM_MODEL = "gemini-3.5-flash-lite"

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"Data file not found at: {DATA_PATH}")

if not (LLM_MODEL == "gemini-3.5-flash-lite" or LLM_MODEL == "gemini-3.1-flash-lite"):
    raise ValueError("Not an acceptable model.")


# Checking wether the questions and the output flags are valid or not
# Reading the questions.json
if not os.path.exists(os.path.join(parent_dir, args.questions)):
    raise FileNotFoundError(f"The file {args.questions} does not exists. Please pass in a valid path.")

with open(args.questions, "r", encoding="UTF-8") as file:
    data = json.load(file)
    if not isinstance(data, list):
        raise TypeError("The data provided in questions.json is not of appropriate format.")

    # Checking wether the /traces folder exists, if not then I create the folder for further usage
    if not os.path.exists(os.path.join(parent_dir, "traces")):
        os.makedirs(os.path.join(parent_dir, "traces"), exist_ok=True)

    answers = []
    for question in data:
        answer = {
            "id": question["id"],
            "verdict": "needs_human_review",
            "confidence": 0.0,
            "evidence": [],
            "accounts_flagged": [],
            "plan_revisions": 0,
            "tool_calls": [],
            "total_cost": 0
        }
        answers.append(answer)

        with open(os.path.join(parent_dir, "traces", f"{question["id"]}.json"), "w", encoding="UTF-8") as trace_file:
            trace = {
                "id": question["id"],
                "model": LLM_MODEL,
                "status": "Stub",
                "plan": [],
                "revisions": [],
                "tool_calls": []
            }
            json.dump(trace, trace_file, indent=4)

    # Writing to the output file here as the answers
    with open(os.path.join(parent_dir, args.output), "w", encoding="UTF-8") as f:
        json.dump(answers, f, indent=4)
