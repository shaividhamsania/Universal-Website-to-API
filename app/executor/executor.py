#This file receives planner object and executes those steps in order

from app.browser import launch_browser
from app.workflow.models import Workflow
from app.workflow.actions import Action

def execute_workflow(workflow: Workflow) -> dict:     #Takes workflow returns dictionary of execution results

    playwright, browser= launch_browser()

    page= browser.new_page()

    results= []

    try:
        for step in workflow.steps:     #iterates through each step in order

            if step.action == Action.NAVIGATE:
                page.goto(step.target)

            elif step.action == Action.CLICK:
                page.locator(step.target).click()

            elif step.action == Action.TYPE:
                page.locator(step.target).fill(step.value)

            elif step.action == Action.SELECT:
                page.locator(step.target).select_option(step.value)

            elif step.action == Action.CHECK:
                page.locator(step.target).check()

            elif step.action == Action.UNCHECK:
                page.locator(step.target).uncheck()

            elif step.action == Action.WAIT:
                page.wait_for_timeout(int(step.value))     #value is string value of wait time here that we convert to int here

            elif step.action == Action.SCROLL:
                page.mouse.wheel(0, int(step.value))      #scrolls page vertically

            elif step.action == Action.EXTRACT:
                elements = page.locator(step.target)

                results.append(
                    elements.all_text_contents()       #extracts and adds all the text extracted into the dictionary (ONE OF THE MAIN STEPS)
                )

            elif step.action == Action.DOWNLOAD:
                raise NotImplementedError(
                    "Download execution will be added after the core executor works."     #will add later if needed
                )

            elif step.action == Action.UPLOAD:       
                page.locator(step.target).set_input_files(step.value)       #uses playwright's built-in file upload capabilities


        return {
            "url": page.url,
            "results": results,
        }

    finally:      #Even if one of the workflow step fails, browser closes
        browser.close()
        playwright.stop()