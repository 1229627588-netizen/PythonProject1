import requests
from lxml import html
from openai.types.responses import response_local_environment

target_url = "https://www.tiobe.com/tiobe-index"

response = requests.get(target_url)

# print(response.text)

document = html.fromstring(response.text)

th_list = document.xpath('//th/text()')


  