from __future__ import annotations

from typing import TYPE_CHECKING

from bottle import template

if TYPE_CHECKING:
    from bottle import Bottle, SimpleTemplate


def render(web_app: Bottle, tpl_name: str, **context) -> SimpleTemplate:
    """Include required functions in the templating system"""
    # We should be able to call named urls via `url` function
    context["url"] = web_app.get_url
    return template(tpl_name, **context)
