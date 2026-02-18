import requests
from typing import Any, Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class TestRailTestCaseRetrieverSchema(BaseModel):
    '''Input schema for TestRailTestCaseRetriever.'''
    base_url: str = Field(..., description="Base URL of the TestRail instance (e.g., https://yourcompany.testrail.io)")
    username: str = Field(..., description="Username for TestRail authentication")
    api_key: str = Field(..., description="API key for TestRail authentication")
    project_name: str = Field(..., description="Name of the project to validate and retrieve test cases from")
    ignore_projects: list[str] = Field(..., description="List of project names to ignore during validation")


class TestRailTestCaseRetriever(BaseTool):
    '''
    TestRailTestCaseRetriever - A tool to authenticate, validate projects and folders, and retrieve test cases from TestRail.
    '''

    name: str = "TestRail Test Case Retriever"
    description: str = "A tool to authenticate, validate projects and folders, and retrieve test cases from TestRail."
    args_schema: Type[BaseModel] = TestRailTestCaseRetrieverSchema

    def _run(self, base_url: str, username: str, api_key: str, project_name: str, ignore_projects: list[str]) -> Any:
        try:
            print(f"Authenticating and retrieving test cases for project: {project_name}")

            # Authenticate and retrieve projects
            auth = (username, api_key)
            projects_url = f"{base_url}/index.php?/api/v2/get_projects"
            response = requests.get(projects_url, auth=auth,verify=False)
            print(response)
            response.raise_for_status()
            projects = response.json()

            print("Retrieving test cases from TestRail")

            print(projects)

            # Validate project existence
            project = next((p for p in projects["projects"] if p['name'] == project_name and p['name'] not in ignore_projects), None)
            if not project:
                return {"error": f"Project '{project_name}' not found or is in the ignore list."}

            # Retrieve test cases
            project_id = project['id']
            print(project_id)
            cases_url = f"{base_url}/index.php?/api/v2/get_cases/{project_id}"
            response = requests.get(cases_url, auth=auth,verify=False)
            response.raise_for_status()
            test_cases = response.json()

            print(test_cases)

            # Extract test case IDs
            test_case_ids = [case['id'] for case in test_cases["cases"]]
            total_test_cases = len(test_case_ids)

            return {
                "total_test_cases": total_test_cases,
                "test_case_ids": test_case_ids
            }

        except requests.RequestException as e:
            return {"error": f"Error retrieving test cases: {str(e)}"}



if __name__ == "__main__":
    import json

    # Instantiate the tool
    tool = TestRailTestCaseRetriever()

    # ---- Test input (replace with real values) ----
    base_url = "https://nevece1452.testrail.io"
    username = "nevece1452@naprb.com"
    api_key = "W4AyvO9KpXnyIn7uLEEL-K/HneETE2/O3RV44D2Pm"
    project_name = "Demoproject"
    ignore_projects = []

    # ---- Run the tool ----
    result = tool._run(
        base_url=base_url,
        username=username,
        api_key=api_key,
        project_name=project_name,
        ignore_projects=ignore_projects
    )

    # ---- Pretty print result ----
    print("\n=== TestRail Test Case Retriever Output ===")
    print(json.dumps(result, indent=2))
