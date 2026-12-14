"""Entry point for desktop agents and MCP bundles. stdout is protocol-only."""

from server import main


if __name__ == "__main__":
    main(default_transport="stdio")
