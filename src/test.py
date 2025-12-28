from nanonetsclient  import NanonetsClient
import certifi
import requests
from requests.auth import HTTPBasicAuth

def test():

    # client = NanonetsClient(api_key="6de9fc9e-e078-11f0-8056-6ee997848803")

    # # List existing workflows / models
    # workflows = client.workflows.list()
    # print(workflows)
    print(certifi.where())
    response = requests.get(
        "https://app.nanonets.com/api/v4/workflows",
        auth=HTTPBasicAuth("6de9fc9e-e078-11f0-8056-6ee997848803", ""),
        verify=False  # disables SSL verification
    )
    print(response.json())