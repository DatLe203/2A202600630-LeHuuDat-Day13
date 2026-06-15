import os
from dotenv import load_dotenv
load_dotenv()

# Map LANGFUSE_BASE_URL to LANGFUSE_HOST if set
if "LANGFUSE_BASE_URL" in os.environ and "LANGFUSE_HOST" not in os.environ:
    os.environ["LANGFUSE_HOST"] = os.environ["LANGFUSE_BASE_URL"]

# Strip any surrounding quotes from credentials
for key in ["LANGFUSE_SECRET_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_HOST"]:
    if key in os.environ:
        os.environ[key] = os.environ[key].strip('"').strip("'")

from langfuse import get_client
 
langfuse = get_client()

print("Checking connection to:", os.environ.get("LANGFUSE_HOST"))
 
# Verify connection
if langfuse.auth_check():
    print("Langfuse client is authenticated and ready!")
else:
    print("Authentication failed. Please check your credentials and host.")
