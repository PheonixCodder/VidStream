
from env import Secrets
import boto3
import json

secrets = Secrets()

sqs_client = boto3.client(
    "sqs",
    region_name=secrets.AWS_REGION,
)


ecs_client = boto3.client(
    "ecs",
    region_name=secrets.AWS_REGION,
)

def poll_sqs():
    while True:
        try:
            response = sqs_client.receive_message(
                QueueUrl=secrets.AWS_SQS_VIDEO_PROCESSING,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=10,
            )

            if "Messages" not in response:
                continue

            for message in response["Messages"]:
                message_body = json.loads(message.get("Body", "{}"))

                if (
                    "Service" in message_body
                    and "Event" in message_body
                    and message_body.get("Event") == "s3:TestEvent"
                ):
                    sqs_client.delete_message(
                        QueueUrl=secrets.AWS_SQS_VIDEO_PROCESSING,
                        ReceiptHandle=message["ReceiptHandle"],
                    )
                    continue

                if "Records" in message_body:
                    s3_record = message_body["Records"][0]["s3"]
                    bucket_name = s3_record["bucket"]["name"]
                    s3_key = s3_record["object"]["key"]

                    response = ecs_client.run_task(
                        cluster=secrets.AWS_ECS_CLUSTER,
                        launchType="FARGATE",
                        taskDefinition=secrets.AWS_ECS_TASK_DEFINITION,
                        overrides={
                            "containerOverrides": [
                                {
                                    "name": "video-transcoder",
                                    "environment": [
                                        {"name": "S3_BUCKET", "value": bucket_name},
                                        {"name": "S3_KEY", "value": s3_key},
                                    ],
                                }
                            ]
                        },
                        networkConfiguration={
                            "awsvpcConfiguration": {
                                "subnets": secrets.AWS_ECS_SUBNETS.split(","),
                                "assignPublicIp": "ENABLED",
                                "securityGroups": secrets.AWS_ECS_SECURITY_GROUPS.split(","),
                            }
                        },
                    )

                    print(response)
                    sqs_client.delete_message(
                        QueueUrl=secrets.AWS_SQS_VIDEO_PROCESSING,
                        ReceiptHandle=message["ReceiptHandle"],
                    )
        except Exception as e:
            print(f"Error processing SQS message: {str(e)}")
            continue


poll_sqs()
