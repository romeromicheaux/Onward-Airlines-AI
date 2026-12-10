
import boto3
from botocore.config import Config
from botocore.exceptions import (
    ClientError,
    BotoCoreError,
    ProfileNotFound,
)

AWS_PROFILE = "flight-rebooking"
AWS_REGION = "us-east-1"
MODEL_ID = "us.anthropic.claude-sonnet-4-6"

BEDROCK_CONFIG = Config(
    connect_timeout=10,
    read_timeout=45,
    retries={"max_attempts": 2, "mode": "standard"}
)


def ask_bedrock(prompt):
    try:
        session = boto3.Session(profile_name=AWS_PROFILE)

        client = session.client(
            "bedrock-runtime",
            region_name=AWS_REGION,
            config=BEDROCK_CONFIG
        )

        response = client.converse(
            modelId=MODEL_ID,
            messages=[
                {
                    "role": "user",
                    "content": [{"text": prompt}]
                }
            ],
            inferenceConfig={
                "maxTokens": 500,
                "temperature": 0.2
            }
        )

        return response["output"]["message"]["content"][0]["text"]

    except (
        ClientError,
        BotoCoreError,
        ProfileNotFound,
        KeyError,
        IndexError,
        TypeError
    ) as error:
        print(f"Bedrock connection or response failure: {error}")
        return (
            "AI explanation unavailable. "
            "The deterministic flight selection remains in effect. "
            "Passenger approval is still required."
        )


if __name__ == "__main__":
    print("Testing Flight Rebooking Agent AWS connection...")
    print(f"AWS Profile: {AWS_PROFILE}")
    print(f"AWS Region: {AWS_REGION}")
    print(f"Claude Model: {MODEL_ID}")
    print("-" * 50)

    result = ask_bedrock(
        "Reply with exactly: Flight Rebooking Agent connected successfully."
    )

    print(result)
