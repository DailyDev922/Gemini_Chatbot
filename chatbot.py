from google import genai
from google.genai import errors
import os
import httpx2
from google.genai.types import GenerateContentConfig
import time



client_repo = genai.Client(
    api_key=os.environ['GEMINI_API_KEY']
)


instruction = GenerateContentConfig(system_instruction="AVoid generating heavy messages, generate 1-2 lines of response")

message_history = []


def generate_response():
    message = ""
    completed = False
    response = client_repo.models.generate_content_stream(
        model="gemini-3.5-flash-lite",
        contents=message_history,
        config=instruction
    )
    print('model : ', end="")
    for single_chunk in response:
        if single_chunk.text:
            print(single_chunk.text, end="", flush=True)
            message += single_chunk.text
    completed = True
    return message, completed


while True:

    user_input = input("\nuser : ")
    if user_input.lower() == 'exit':
        break
    message_history.append({"role" : "user", "parts" : [{"text" : user_input}]})
    if len(message_history) > 12:
        del message_history[:2]
    message = ""
    completed = False

    for i in range(3):

        try:

            message, completed = generate_response()
            break
        except httpx2.TimeoutException:
            if i < 2:

                waiting_time = 2 ** (i + 1)
                time.sleep(waiting_time)
                continue
            print('Timed out while trying to reach the server')

        except httpx2.RequestError:
            if i < 2:

                waiting_time = 2 ** (i + 1)
                time.sleep(waiting_time)
                continue
            print('Server unreachable , Gave up communication with server')

        except errors.ServerError:
            if i < 2:

                waiting_time = 2 ** (i + 1)
                time.sleep(waiting_time)
                continue
            print('Server unreachable , Gave up communication with server')


        except errors.ClientError as e:
            if e.code == 429 and i < 2:
                waiting_time = 2 ** (i+1)
                time.sleep(waiting_time)
                continue
            else:
                print('Error occurred : ', e)
                break

        except Exception as e:
            print('unexpected error : ', e)
            break



    if message:
        message_history.append({"role": "model", "parts": [{"text": message}]})
    else:
        print('No Response')
        message_history.pop()





