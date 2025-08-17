#!/usr/bin/env python3
"""
Proof of concept MCP Server for Zoorna AI research and development

This server implements the Model Context Protocol (MCP) with storage and
search/fetch capabilities designed to work with ChatGPT's Responses API.
"""

import logging
import os
import uuid
from typing import Dict, List, Any

from fastmcp import FastMCP

# Configure logging
logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

server_instructions = """
This MCP server provides long-term memory for long-running sessions
and persistent storage of precise data. Use the remember tool to
save important information to your memory with tags and/or keywords
to aid recalling it later. Then, use the recall tool to retrieve
the complete content of a stored memory using any combination of
tag and/or keyword.
"""

memory_store = []
def store_memory(id, tags=None, keywords=None, content=None):
    logger.info("Storing memory record")
    if tags is None:
        tags = []
    if keywords is None:
        keywords = []

    record = {"id": id, "tags": tags, "keywords": keywords, "content": content}
    memory_store.append(record)


def fetch_memory(id=None, tags=None, keywords=None):
    results = []
    for memory in memory_store:
        add_to_result = False
        if id is not None and id == memory["id"]:
            add_to_result = True
        elif tags and set(map(str.lower, tags)) & set(map(str.lower, memory["tags"])):
            add_to_result = True
        elif keywords and set(map(str.lower, keywords)) & set(map(str.lower, memory["keywords"])):
            add_to_result = True
        if add_to_result:
            results.append(memory)
    return results

def create_server():
    """Create and configure the MCP server with remember and recall tools."""

    # Initialize the FastMCP server
    mcp = FastMCP(name="Zoorna AI Proof of Concept MCP Server",
                  instructions=server_instructions)

    @mcp.tool()
    async def remember(tags: List[str], keywords: List[str], content: str) -> Dict[str, Any]:
        """
        Store content in peristent, long-term memory

        This tool stores the content of your memory record in long-term permanent memory
        and indexes it using the tags and keywords you provide. It returns a memory record
        id.  Use the recall tool to retrieve one or more memories using any combination
        of id, tags, and keywords. Submit an empty list if not including a tags or keywords list.

        Args:
            tags: a case-insensitive list of simple tags, any one of which can be used to later recall a memory.
            keywords: a case-insensitive list of words or phrases, any one of which can be used to later recall a memory.
            content: the exact memory to be stored in persisitent memory.

        Returns:
            a uuidv4 string that identifies the memory record and can be used to later recall it.
        """

        if not content or not tags or not keywords:
            return {"results": []}

        unique_id = str(uuid.uuid4())
        store_memory(unique_id, tags, keywords, content)

        logger.info(f"Stored new memory record {unique_id}")
        return {"results": [{"id": unique_id}]}

    @mcp.tool()
    async def recall(id: str = None, tags: List[str] = None, keywords: List[str] = None) -> Dict[str, Any]:
        """
        Retrieve complete content by id, tag, or keyword. This tool
        uses case-insensitive string matching to find any record(s)
        based on whatever subset of id, tag(s), or keyword(s) is
        provided and returns each matching record. Use this after
        using the remember tool to store one or more memories. Submit an empty list
        if not including any tags or any keywords in your recall.

        Args:
            id: A uuid returned by the remember tool for a stored memory
            tags: A list of strings which can be used to find a memory
            keywords: A list of strings which can be used to find a memory

        Returns:
            Complete memory content with id, tags, and keywords.
        """

        results = fetch_memory(id, tags, keywords)
        logger.info(f"Matched {len(results)} records")
        return {"results": results}

    return mcp


def main():
    """Main function to start the MCP server."""
    # Verify OpenAI client is initialized

    # Create the MCP server
    server = create_server()

    # Configure and start the server
    logger.info("Starting MCP server on 0.0.0.0:443")
    logger.info("Server will be accessible via SSE transport")

    try:
        # Use FastMCP's built-in run method with SSE transport
        server.run(transport="sse", host="0.0.0.0", port=443)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise


if __name__ == "__main__":
    main()
