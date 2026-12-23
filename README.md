# Plandalf for Sphinx

Add a Buy button, an inline Checkout or a Deadline timer to articles and pages. Sellers need a [Plandalf account](https://plandalf.com). Free for your first $2k in sales.

Setup guide with screenshots: https://plandalf.com/docs/frameworks/sphinx

Tested Python 3.13.12, Sphinx 9.2.0 and MyST Parser 5.2.1. Install with

```sh
python -m pip install https://github.com/plandalf/sphinx-plandalf/releases/download/v1.0.0/sphinx_plandalf-1.0.0-py3-none-any.whl
```

In conf.py append to your extensions list. Install and enable myst_parser for Markdown. Remove any duplicate SDK tag.

```python
extensions.append("sphinx_plandalf")
plandalf_host = "admin.plandalf.dev"
plandalf_mode = "live"
plandalf_load_on_every_page = False
```

Use reStructuredText directives

```rst
.. plandalf-buy:: course
   :label: Buy now
   :frame: modal
   :size: standard
   :align: center
   :css: primary
   :timer: spring

.. plandalf-checkout:: https://shop.plandalf.dev/o/course
   :mode: test

.. plandalf-timer:: spring
   :frame: bar
```

Or MyST Markdown

~~~~md
```{plandalf-buy} course
:label: Buy now
```

```{plandalf-checkout} course
```

```{plandalf-timer} spring
```
~~~~

HTML pages display elements. Other builders use Checkout links and omit timers. Run serial builds. Run `python test.py` from source with dependencies installed.

- Buy button opens a Checkout. Inline Checkout displays it in the page. Checkout link accepts a slug or the final path segment of a pasted HTTP or HTTPS link.
- Deadline timer shows the time remaining. Use the Timer slug after plandalf-timer or in the button's optional timer setting. Deadline timers need your shop's own host ending in .plandalf.dev. Enter the hostname alone.
- Button text (label) defaults to Buy now. CSS class (css) defaults to plandalf-button. Alignment (align) accepts left, center or right.
- Opens as (frame on a button) accepts modal (Centred box), slideout (Panel from the side), bottom (Sheet from the bottom) or fullscreen (Full screen).
- Checkout size (size) accepts standard, compact, wide or fullscreen.
- Shows as (frame on a timer) accepts inline (In the page), bar (Floating bar) or banner (Strip at the top of the page).
- Mode (mode) accepts live or test. Leave out for the site default. For Test, add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account; without both the checkout is live even when you choose Test.

The browser loads Plandalf's script at https://<host>/js/plandalf-sdk.js asynchronously once per HTML page with an element or on every HTML page if enabled. It can request Checkout and timer data from Plandalf. No API key or build-time Plandalf requests. See [content security policy](https://plandalf.com/docs/help/troubleshooting#csp).

MIT licence. Remove the elements and plugin configuration before uninstalling and rebuilding.

The button and the inline Checkout were opened in Chrome on 23 December 2026, at 1280 and 390 pixels wide. No test payment was made.
