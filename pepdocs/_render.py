"""Render PEPs with rich formatting"""

# Standard library imports
import os
import subprocess
import sys

# Third party imports
from rich.console import Console
from rich.markdown import Markdown
from rich.syntax import Syntax


def render_to_terminal(text: str, is_markdown: bool = False) -> None:
    """Render text to terminal with rich formatting and pager if appropriate
    
    Args:
        text: The text content to render (RST or Markdown)
        is_markdown: Whether the text is in Markdown format (True) or RST (False)
    """
    # Check if output is a terminal
    if not sys.stdout.isatty():
        # Not a terminal, just print plain text
        print(text)
        return
    
    # Check PAGER environment variable for color support
    pager = os.environ.get("PAGER", "")
    use_colors = "less -r" in pager or "less -R" in pager or pager == ""
    
    # Create console with appropriate color settings
    console = Console(force_terminal=True, color_system="auto" if use_colors else None)
    
    # Render content
    if is_markdown:
        rendered = Markdown(text, code_theme="monokai")
    else:
        # For RST, use syntax highlighting
        rendered = Syntax(text, "rst", theme="monokai", line_numbers=False)
    
    # Check if we should use a pager
    if pager:
        # Use the configured pager
        try:
            # Capture rich output to string
            with console.capture() as capture:
                console.print(rendered)
            output = capture.get()
            
            # Send to pager
            subprocess.run(pager, shell=True, input=output, text=True, check=False)
        except (subprocess.SubprocessError, KeyboardInterrupt):
            # If pager fails or user interrupts, fall back to direct output
            console.print(rendered)
    else:
        # No pager configured, use rich's built-in paging with less if available
        with console.pager(styles=use_colors):
            console.print(rendered)
