#!/bin/sh
# Records the session for the "stripped -O2" agent post: one real Claude Code
# session (`claude -p`) that looks for dangerous calls in ./compress with
# Fission's MCP server (`fission_cli mcp`). Nothing in the post is retyped.
#
#   capture.sh /path/to/fission_cli
#
# Writes, next to this script:
#   session.jsonl   the conversation from the stream-json output: the init
#                   event's model, tools and MCP status, every assistant
#                   message (text and tool calls), every tool result, and the
#                   final turn count, duration and cost. Texts, tool inputs
#                   and results are copied unchanged; account and machine
#                   metadata (rate limits, local paths, session ids, thinking
#                   signatures) is left out, and the home directory in
#                   paths is written as ~.
#   prompt.txt      the prompt, exactly as sent
#   PROVENANCE.txt  Claude Code version, model, fission_cli version, sample hash
#
# Needs claude (signed in), docker and jq. The agent sees only the stripped
# binary, never the source. Its tools: every tool of fission_cli mcp, and a
# Bash tool that may only run `python3` and `run-linux`, which runs the binary
# in a throwaway ubuntu:24.04 linux/amd64 container with the work directory
# mounted read-only.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
cli=${1:?path to fission_cli}
cli=$(cd "$(dirname "$cli")" && pwd)/$(basename "$cli")
model=${FISSION_DEMO_MODEL:-claude-sonnet-5-5}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/work" "$tmp/bin"
cp "$here/compress" "$tmp/work/"
cat > "$tmp/bin/run-linux" <<'RUN'
#!/bin/sh
# run-linux ./program [args...]: run a Linux x86-64 program from the current
# directory in a throwaway container (directory mounted read-only).
exec docker run --rm --platform linux/amd64 -v "$PWD":/w:ro -w /w ubuntu:24.04 "$@"
RUN
chmod +x "$tmp/bin/run-linux"
jq -n --arg cli "$cli" '{mcpServers: {fission: {command: $cli, args: ["mcp"]}}}' > "$tmp/mcp.json"

cat > "$here/prompt.txt" <<'PROMPT'
./compress is a stripped x86-64 Linux build of a real command-line program; you have only the binary. Using the fission tools, find where input the program does not control (command-line arguments, file names, file contents) reaches a call that can corrupt memory or run commands. For each finding, explain the path from the input to the call and how sure you are. You may confirm a finding by running the program with: run-linux ./compress <args>
PROMPT

(cd "$tmp/work" && PATH="$tmp/bin:$PATH" claude -p "$(cat "$here/prompt.txt")" \
  --model "$model" \
  --setting-sources "" \
  --strict-mcp-config --mcp-config "$tmp/mcp.json" \
  --tools Bash \
  --allowedTools 'mcp__fission__*' 'Bash(run-linux:*)' 'Bash(python3:*)' \
  --no-session-persistence \
  --output-format stream-json --verbose < /dev/null) > "$tmp/stream.jsonl"

jq -c '
  if .type == "system" and .subtype == "init" then
    {type: "init", model, tools, mcp_servers: [.mcp_servers[] | {name, status}]}
  elif .type == "assistant" then
    {type: "assistant", content: [.message.content[]
      | select(.type == "text" or .type == "tool_use")
      | if .type == "text" then {type, text} else {type, id, name, input} end]}
    | select(.content | length > 0)
  elif .type == "user" then
    {type: "user", content: [.message.content[]? | select(.type == "tool_result")
      | {type, tool_use_id, is_error, content}]}
    | select(.content | length > 0)
  elif .type == "result" then
    {type: "result", subtype, is_error, num_turns, duration_ms, total_cost_usd, result}
  else empty end' "$tmp/stream.jsonl" | sed "s#$HOME#~#g" > "$here/session.jsonl"

jq -r 'select(.type == "result") | "result: \(.subtype), \(.num_turns) turns, \(.duration_ms) ms, USD \(.total_cost_usd)"' "$here/session.jsonl"
{
  echo "claude: $(claude --version)"
  echo "model: $(jq -r 'select(.type == "init") | .model' "$here/session.jsonl")"
  echo "fission_cli: $("$cli" --version)"
  if command -v sha256sum >/dev/null; then sum=sha256sum; else sum="shasum -a 256"; fi
  echo "sample: ./compress, ncompress 4.2.4 built by ./build.sh; sha256 $($sum "$here/compress" | cut -d' ' -f1)"
  echo "captured: $(date -u +%Y-%m-%dT%H:%M:%SZ) on $(uname -sm)"
} > "$here/PROVENANCE.txt"
cat "$here/PROVENANCE.txt"
