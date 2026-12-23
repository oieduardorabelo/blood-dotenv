# dotenv for Blood

Read shell variables and .env files without changing the process environment. Tested on Blood 0.0.19 and 0.0.20.

```blood
namespace app

pub fn main() fails { dotenv.Error } {
    provide { std.sys.Host } {
        let name = dotenv.var("NAME")? ?? "world"
        std.sys.Stdio.eprintln("Hello, $name")
    }
}
```

## Install

Install from your application’s package directory.

```sh
blood pkg add github:oieduardorabelo/blood-dotenv@v0.0.6 --name dotenv --caps Env,Fs
```

To test locally, include this directory in a Blood workspace and add `Dep { name: "dotenv" }` to the app.

## Read once

```blood
let config = dotenv.open(dotenv.Options {})?
let host = config.var("HOST") ?? "localhost"
let port = config.var("PORT") ?? "3000"
```

- `dotenv.var(key)?` checks the shell first. If missing, it looks for the nearest .env starting in the working directory and moving up to the root. A missing file or key returns `.None`. Use `open` for multiple lookups to avoid rereading the file.
- `dotenv.find(start)?` returns the nearest .env path starting in the given directory. `config.path` shows the file actually loaded.
- `Options { path: .Some("local.env") }` reads only that file and reports a missing file. Use this when a parent directory may contain an unrelated .env.
- `override_env: true` gives file values priority over shell values for both lookups and interpolation. An empty string counts as a value.
- `strict: false` skips malformed entries. Check `config.document.invalid_lines` for their starting line numbers. Strict mode stops at the first error. An unclosed quote can consume all remaining lines.
- `interpolate: false` keeps references literal.
- Set `BLOOD_DOTENV_DISABLED` in the shell to `1`, `true`, `yes`, `on`, `y` or `t` (case insensitive) to skip file reads in `open` and `var`. Shell variables remain available.

## Parse without shell access

`dotenv.parse(text)?` returns a string map. `dotenv.load(path)?` explicitly reads a UTF-8 file and parses it the same way. These functions use earlier file assignments only. They ignore the disable flag and never read the shell. Use `dotenv.parse_document(text)?` to also inspect bare keys in `.unset`.

```dotenv
DOMAIN=example.org
EMAIL=admin@${DOMAIN}
URL=https://${DOMAIN}:${PORT:-443}
MESSAGE="Hello
World"
EMPTY=
UNASSIGNED
```

A reference uses the previous assignment or, with `open`, a shell value. Missing references use the given default or an empty string. Bare `$NAME` stays literal. Substitutions are single pass, including in quoted values. Each parse allows up to 8 MiB of substituted text.

Names use ASCII letters, digits and underscores and cannot start with a digit. Single-quote a key to allow spaces. Optional `export` prefixes and comments are supported. Last assignment wins. A bare key removes an earlier file value. It never deletes a shell variable.

Quoted values can span lines. Single quotes decode escaped backslashes and apostrophes. Double quotes also decode escaped double quotes and `\\a`, `\\b`, `\\f`, `\\n`, `\\r`, `\\t` and `\\v`. No shell commands run.

Keep secrets out of Git.

## Edit files

- `dotenv.get_key(path, key)?` reads one value from a file.
- `dotenv.set_key(path, key, value)?` updates every occurrence or appends a new assignment. It creates a missing file.
- `dotenv.unset_key(path, key)?` removes all occurrences, including their inline comments.

Both edits return true when the file changed. They preserve unrelated lines, line endings, export prefixes and inline comments on updated entries. Updated values use double quotes, with escapes for quotes, backslashes and line breaks. References like `${NAME}` still expand on read. Edits reject malformed input and symbolic link targets. Blood writes the result atomically. Concurrent edits are not locked.

## Command line

Build the CLI from the repository root. These examples use a separate file.

```sh
blood build dotenv_cli.main -o .blood/dotenv
.blood/dotenv -f demo.env set NAME Earth
.blood/dotenv -f demo.env get NAME
.blood/dotenv -f demo.env list
.blood/dotenv -f demo.env run -- printenv NAME
.blood/dotenv -f demo.env unset NAME
```

The commands default to `.env` in the working directory. Use `-f PATH` or `--file PATH` before the command to select a file. The CLI never edits a parent directory by discovery.

- `get` and `list` print file values to stdout, including secrets. They use file-only interpolation.
- `set` and `unset` are silent. Command arguments can appear in shell history or process listings. Avoid typing secrets on the command line.
- `run -- COMMAND [ARGS...]` starts a child with shell values taking priority. Use `run --override -- COMMAND` to prefer file values. Only use trusted files. The child receives UTF-8 environment entries and inherits stdout and stderr. No shell is added. The disable flag skips the file for `run`.
- The CLI returns 1 on errors or missing keys, 2 on invalid usage, and the child's exit code when a command runs.

## Tests

Build the CLI before running the full suite from the repository root. The Blood tests run the compiled binary in temporary directories on macOS or Linux. The child process test uses `/bin/sh`.

```sh
blood check
blood build dotenv_cli.main -o .blood/dotenv
blood test
blood lint
```

## License

[MIT](LICENSE)
