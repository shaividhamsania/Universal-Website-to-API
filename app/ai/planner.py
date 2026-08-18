#Planner produces the workflow

import json
import ollama

from dataclasses import asdict
from app.analyzer.models import PageAnalysis

from app.workflow.models import Workflow, WorkflowStep
from app.workflow.actions import Action


def build_analysis_context(analysis: PageAnalysis,) -> dict:

    """ Converts a PageAnalysis object into a dictionary
    that can be sent to an LLM. """

    return asdict(analysis)       #Built-in dataclasses func that converts objects into dictionaries
    #To send a dictionary representing an analyzed page to an LLM


def build_workflow(workflow_data: dict, url: str)->Workflow:

    workflow= Workflow(url=url) #creates an empty workflow

    #the loop runs once for every browser action i.e. after each workflowstep
    for step in workflow_data["steps"]:

        action = Action(step["action"])

        target = step["target"]

        if action == Action.NAVIGATE:
            target = url

        workflow.steps.append(
            WorkflowStep(
                action=action,
                target=target,
                value=step.get("value") or "",
            )
        )
        
    return workflow

def generate_workflow(analysis: PageAnalysis, user_goal: str,) -> str:

    """
    Entry point for every AI request.
    Uses the local LLM to generate a browser workflow.
    """

    context = build_analysis_context(analysis)

    #f-string (multi-line string hence the """) prompting the llm of what to do
    prompt = f"""You are an expert browser automation planner.

A webpage has already been analyzed.

Website Analysis:


{json.dumps(context, indent=2)}

User Goal:

{user_goal}

You MUST use ONLY the following actions:

- navigate
- click
- type
- select
- check
- uncheck
- wait
- scroll
- extract
- upload
- download

Do not invent new action names.

Use "extract" when information needs to be collected from the webpage.

Only use "wait" when the webpage requires waiting for a specific amount of time.
For "wait", value MUST be a number representing milliseconds.
Do not use "wait if no waiting is necessary.

Only use "scroll" when scrolling is necessary.
For "scroll", value MUST be a number representing vertical scroll amount.

For "click", "type", "select", "check", "uncheck", "extract", and "upload", target MUST be a valid CSS selector or XPath that matches an element identified in the Website Analaysis.

For "extract", target MUST select the actual elements containing the information requested by the user.

Do not invent IDs, classes, selectors, or XPath expressions.
Use selectors that are supported by the Website Analysis.

Do not create unnecessary steps.

The first step MUST be a navigate action.

For the navigate action:
- action MUST be "navigate"
- target MUST be exactly this URL: {analysis.url}
- value MUST be ""

For every extract action:
- action MUST be "extract"
- target MUST be an actual CSS selector or XPath selector from the Website Analysis
- target MUST come from the selector field of a text_elements entry
- value should describe what is being extracted, such as "quote" or "author"

Never use descriptions such as "text_elements[...] " as selectors.

Never invent, modify, combine, or generate a new selector.

Do not use "scroll" unless it is necessary.

Do not use unnecessary actions.

Generate ONLY valid JSON.

Format:

{{
  "steps": [
    {{
      "action": "",
      "target": "",
      "value": ""
    }}
  ]
}}
"""

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    workflow_data= json.loads(response.message.content)   
    #since response is a python object returned by ollama library
    #message is another python object inside response that contains fields like content, images, etc
    #response.message.content is a text(string) that the model generated

    #remember JSON is just text that looks like a dictionary
    #json.loads converts that string type into a dictionary type
    #remember json.dumps converted a Python object into a JSON string
    #whereas json.loads does the vice versa

    return build_workflow(workflow_data, analysis.url,)
    #so now we're returning workflow object instead of the dictionary that json.loads(response.message.content) gave