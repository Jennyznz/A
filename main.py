import os, argparse, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Gemini API key not found")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    contents = args.user_prompt
    is_verbose = args.verbose

    messages = [types.Content(role="user", parts=[types.Part(text=contents)])]
    client = genai.Client(api_key=api_key)

    if is_verbose:
        print(f"User prompt: {contents}")

    for _ in range(20):
        generated_content = call_model(client, messages)
        metadata = generated_content.usage_metadata
        candidates = generated_content.candidates

        if candidates:
            for candidate in candidates:
                messages.append(candidate.content)
        
        if is_verbose:
            if metadata is None:
                raise RuntimeError("No metadata found in generated content")
            else:
                print(f"Prompt tokens: {metadata.prompt_token_count}")
                print(f"Response tokens: {metadata.candidates_token_count}")
        function_calls = generated_content.function_calls
        
        if not function_calls:
            # print("Final response:")
            print(generated_content.text)
            return

        else:
            function_results = []
            for call in function_calls:
                # print(f" - Calling function: {call.name}")
                function_call_result = call_function(call, is_verbose)
                if len(function_call_result.parts) == 0:
                    raise Exception("Call function returns an empty Content object")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("FunctionResponse object is somehow None")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Call function does not return a function result")
                function_results.append(function_call_result.parts[0])
                if is_verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_results))
    print("Maximum number of iterations is reached")
    sys.exit(1)

def call_model(client, messages):
    generated_content = client.models.generate_content(model="gemini-2.5-flash", 
                                                    contents=messages,
                                                    config=types.GenerateContentConfig(tools=[available_functions],
                                                                                        system_instruction=system_prompt),
                                                    )
    return generated_content
    
main()