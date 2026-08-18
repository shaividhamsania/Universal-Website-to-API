from playwright.sync_api import Page


def extract_buttons(page: Page):
    buttons = []

    button_elements = page.locator("button")

    for button in button_elements.all():

        #Storing dictionaries and not objects cause AI can read JSON data
        buttons.append(
            {
                "text": button.text_content(),
                "id": button.get_attribute("id"),
                "class": button.get_attribute("class"),
                "type": button.get_attribute("type")
            }
        )

    return buttons


def extract_text_elements(page):
    elements = page.locator(
        "h1, h2, h3, h4, h5, h6, p, span, small, td, th, li"
    )

    results = []

    for i in range(elements.count()):
        element = elements.nth(i)

        text = element.inner_text().strip()

        #looks at common text elements and for each it gives the ai the tag, text, and selector 
        #instead of making ollama guess
        if text:
            results.append({
                "tag": element.evaluate(
                    "(el) => el.tagName.toLowerCase()"
                ),
                "text": text,
                "selector": element.evaluate(
                    """el => {
                        if (el.id) return "#" + el.id;

                        if (
                            el.className &&
                            typeof el.className === "string"
                        ) {
                            const classes = el.className
                                .trim()
                                .split(/\\s+/)
                                .filter(Boolean);

                            if (classes.length > 0) {
                                return el.tagName
                                    .toLowerCase()
                                    + "."
                                    + classes.join(".");
                            }
                        }

                        return el.tagName.toLowerCase();
                    }"""
                ),
            })

    return results