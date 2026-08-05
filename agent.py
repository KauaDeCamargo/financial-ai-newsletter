from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch

from email_tool import send_email_tool

load_dotenv()

agent = create_agent(
    model=init_chat_model('openai:gpt-4.1-mini'),
    tools=[
        TavilySearch(),
        send_email_tool
    ],
    system_prompt=open('prompts/newsletter.md', encoding='utf-8').read()
)

if __name__ == "__main__":

    result = agent.invoke({
        'messages': [
            {
                'role': 'user',
                'content': 'Send the test email to "kauacamargo40@gmail.com"'
            }
        ] 
    })

    print(result['messages'][-1].content)