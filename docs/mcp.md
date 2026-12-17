# Querying the library from Claude

The knowledge graph has a read-only MCP server. Claude can use it to search the taxonomy, look up records and people, and read claims with the sentence each came from.

The server runs on your machine against your checkout. There is no hosted endpoint yet (see [If you want people to add it by URL](#if-you-want-people-to-add-it-by-url)).

## Install

You need Python 3.11 or newer (`python3 --version`) and a copy of this repository.

```bash
git clone https://github.com/AO-Commons/knowledge-graph.git
cd knowledge-graph
python3 -m pip install -e '.[mcp]'
```

Use `python3 -m pip`. On many macOS setups the bare `pip` command does not exist.

Check it worked:

```bash
aokg-mcp --help 2>/dev/null || echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}' | aokg-mcp
```

A line of JSON naming `ao-commons-knowledge-graph` means it works.

## Claude Desktop

Open **Settings → Developer → Edit Config** (`claude_desktop_config.json`, on macOS at `~/Library/Application Support/Claude/claude_desktop_config.json`). Add `ao-commons` next to any existing servers:

```json
{
  "mcpServers": {
    "ao-commons": {
      "command": "aokg-mcp"
    }
  }
}
```

Restart Claude Desktop. The server appears under the tools icon.

If Claude can't find the command, run `which aokg-mcp` and use the full path:

```json
{
  "mcpServers": {
    "ao-commons": {
      "command": "/full/path/from/which/aokg-mcp"
    }
  }
}
```

## Claude Code

```bash
claude mcp add ao-commons -- aokg-mcp
```

Add `--scope project` to write `.mcp.json` into the repo and share it with everyone using this checkout.

## What to ask

The tools include `coverage`, `search_topics`, `get_topic`, `search_records`, `get_record`, `get_claims`, `get_statement`, `who_found`, `search_concepts`, `tools_for`, `get_author`, `related_records` and `agenda`.

- *What does the library hold on inter-agent trust?*
- *What has Helena Rong written, and who does she write with?*
- *What does the Melting Pot paper claim, and what sentence backs each claim?*
- *Which papers share references with this one?*
- *How much of this library has anyone actually checked?*
- *Which problems on the AO Commons research agenda does no paper here ask yet?*

## Limits

- Little of the library has been checked by a person. `coverage` gives current figures, and every answer carries this caveat.
- Topic tags are a first pass. A claim is a model's reading until a person verifies it.
- It can't answer *"what reduces cascading failures in multi-agent systems?"*, which needs checked claims across the corpus. Ask what the library holds on a subject, then read the quotes.
- When a claim matters, read `quoted_from_the_paper`. The quote is checked word for word against the source. The paraphrase may be wrong.

## Read-only

Filings and verdicts go through [the review site](https://ao-commons.github.io/knowledge-graph/) and a pull request, where a person's name is attached. Agents cannot write unattributed judgments into the gold set.

## Restart after changes

The server loads the corpus once at start-up. After `git pull` or a rebuild, restart Claude.

## If you want people to add it by URL

That needs the server running over HTTP somewhere public. The query layer (`ao_commons_kg.queries`, pure functions) is separate from the transport, and the SDK supports HTTP. It adds hosting and a rate limit. We will host it once enough of the corpus is reviewed.
