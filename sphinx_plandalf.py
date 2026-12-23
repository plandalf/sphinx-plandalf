import re
from html import escape
from typing import ClassVar
from urllib.parse import urlsplit

MODES = ("live", "test")
OPTIONS = {
    "buy": {
        "label": None,
        "mode": MODES,
        "frame": ("modal", "slideout", "bottom", "fullscreen"),
        "size": ("standard", "compact", "wide", "fullscreen"),
        "timer": None,
        "align": ("left", "center", "right"),
        "css": None,
    },
    "checkout": {"mode": MODES},
    "timer": {"frame": ("inline", "bar", "banner")},
}
SLUG = re.compile(r"[a-zA-Z0-9_-]+")
HOST = re.compile(
    r"([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev", re.IGNORECASE | re.ASCII
)
STYLE = "float:none;width:auto;background:#12645d;color:white;padding:.7em 1.3em;border:0;border-radius:8px;font:inherit;cursor:pointer"


def settings(config):
    host = config.get("PLANDALF_HOST", "admin.plandalf.dev")
    mode = config.get("PLANDALF_MODE", "live")
    every = config.get("PLANDALF_LOAD_ON_EVERY_PAGE", False)
    if not isinstance(host, str) or len(host) > 253 or not HOST.fullmatch(host):
        raise ValueError("conf.py: invalid PLANDALF_HOST")
    if mode not in MODES or not isinstance(every, bool):
        raise ValueError(
            "conf.py: use live or test and a boolean for PLANDALF_LOAD_ON_EVERY_PAGE"
        )
    return host.lower(), mode, every


def render(tag, mode, fallback=None):
    name, *args = tag
    kind = name.removeprefix("plandalf-")
    if kind not in OPTIONS or not args:
        raise ValueError(
            "expected plandalf-buy, plandalf-checkout or plandalf-timer and a link or slug"
        )
    slug = args.pop(0)
    if kind != "timer" and re.fullmatch(
        r"https?://[^/\s?#]+/[^\s]*", slug, re.IGNORECASE
    ):
        link = urlsplit(slug)
        if not link.hostname or "\\" in slug:
            raise ValueError("invalid Checkout link")
        slug = link.path.rstrip("/").split("/")[-1]
    values = {}
    for arg in args:
        key, _, value = arg.partition("=")
        if key in values or key not in OPTIONS[kind] or not value.strip():
            raise ValueError(f"invalid or repeated option {key}")
        choices = OPTIONS[kind][key]
        if choices and value not in choices:
            raise ValueError(f"choose {key} from {choices}")
        values[key] = value
    if not SLUG.fullmatch(slug) or not SLUG.fullmatch(values.get("timer", "ok")):
        raise ValueError("invalid Checkout link or Timer slug")
    mode = values.get("mode", mode)
    if fallback:
        return (
            None
            if kind == "timer"
            else (
                values.get("label", "Buy now"),
                f"https://{fallback}/o/{slug}?mode={mode}",
            )
        )
    if kind == "timer":
        return f'<div data-plandalf-promo="{slug}" data-plandalf-frame="{values.get("frame", "inline")}"></div>'
    if kind == "checkout":
        return f'<div data-plandalf-mount="{slug}" data-plandalf-mode="{mode}" style="margin:1em 0; isolation: isolate; width: 100%"></div>'
    extra = "".join(
        f' data-plandalf-{attr}="{values[key]}"'
        for key, attr in (("size", "size"), ("timer", "apply-promo"))
        if key in values
    )
    return (
        f'<div style="margin:1em 0; text-align:{values.get("align", "left")}">'
        f'<button type="button" class="{escape(values.get("css", "plandalf-button"))}" style="{STYLE}" '
        f'data-plandalf-present="{slug}" data-plandalf-mode="{mode}" '
        f'data-plandalf-frame="{values.get("frame", "modal")}"{extra}>{escape(values.get("label", "Buy now"))}</button></div>'
    )


from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.errors import ExtensionError
from sphinx.util.docutils import SphinxDirective


class Element(nodes.General, nodes.Element):
    pass


class Plandalf(SphinxDirective):
    optional_arguments = 1
    final_argument_whitespace = True
    option_spec: ClassVar = {
        k: directives.unchanged for group in OPTIONS.values() for k in group
    }

    def run(self):
        return [
            Element(
                args=[
                    self.name,
                    *self.arguments,
                    *(f"{k}={v or ''}" for k, v in self.options.items()),
                ],
                file=str(self.env.doc2path(self.env.docname)),
            )
        ]


def resolve(app, doctree, docname):
    host, mode, _ = app._plandalf
    html = app.builder.format == "html" and app.builder.name not in ("epub", "epub3")
    for node in doctree.findall(Element):
        try:
            out = render(node["args"], mode, None if html else host)
        except ValueError as exc:
            raise ExtensionError(f"{node['file']}: {exc}") from exc
        if html:
            node.replace_self(nodes.raw("", out, format="html"))
        elif out:
            label, url = out
            if app.builder.name == "text":
                label = f"{label} ({url})"
            node.replace_self(
                nodes.paragraph("", "", nodes.reference("", label, refuri=url))
            )
        else:
            node.replace_self([])


def configure(app):
    try:
        app._plandalf = settings(
            {key.upper(): getattr(app.config, key) for key in DEFAULTS}
        )
    except ValueError as exc:
        raise ExtensionError(str(exc)) from exc


def page(app, pagename, templatename, context, doctree):
    host, _, every = app._plandalf
    if app.builder.name not in ("epub", "epub3") and (
        every or "data-plandalf-" in context.get("body", "")
    ):
        app.add_js_file(f"https://{host}/js/plandalf-sdk.js", loading_method="async")


DEFAULTS = {
    "plandalf_host": "admin.plandalf.dev",
    "plandalf_mode": "live",
    "plandalf_load_on_every_page": False,
}


def setup(app):
    for key, value in DEFAULTS.items():
        app.add_config_value(key, value, "env")
    for kind in OPTIONS:
        app.add_directive("plandalf-" + kind, Plandalf)
    app.add_node(Element)
    app.connect("doctree-resolved", resolve)
    app.connect("builder-inited", configure)
    app.connect("html-page-context", page)
    return {
        "version": "1.0.0",
        "parallel_read_safe": False,
        "parallel_write_safe": False,
    }
