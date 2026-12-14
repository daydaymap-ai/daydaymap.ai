"""Entry point for desktop agents and MCP bundles. stdout is protocol-only."""

from server import main


def run():
    main(default_transport="stdio")


if __name__ == "__main__":
    run()
