from jinja2 import Environment, FileSystemLoader

import config


def render_resume(data: dict) -> str:
    """Fill the HTML template with the resume data."""
    env = Environment(
        loader=FileSystemLoader(config.BASE_DIR / "templates"),
        autoescape=True,  # stops typed HTML from running
    )
    return env.get_template("resume.html").render(data=data)