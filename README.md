# dotenv for Blood

Read a shell variable or fall back to a local `.env` file. Requires Blood 0.0.19 or compatible.

```blood
namespace app

pub fn main() fails { dotenv.Error } {
    provide { std.sys.Host } {
        let name = dotenv.var("NAME")? ?? "world"
        std.sys.Stdio.eprintln("Hello, $name")
    }
}
```

Install from your application's package directory.

```sh
blood pkg add github:oieduardorabelo/blood-dotenv@v0.0.2 --name dotenv --caps Env,Fs
```

Commit the updated `package.blood` and `package.lock`.

- `dotenv.var("NAME")?` checks the process first, including empty values. It reads `.env` from the working directory only when needed. Missing file or key returns `.None`.
- `dotenv.load("local.env")?` reads a file into a map once. Missing files raise a read error.
- `dotenv.parse(text)?` parses a string without filesystem access.

Use one assignment per line. ASCII names start with a letter or underscore and may contain digits. Optional export prefixes, comments, single and double quotes, and empty values work. Double quotes support backslash escapes for newline, carriage return, tab, quote and backslash. Last assignment wins. Quoted values can span lines. Single quotes decode escaped backslashes and apostrophes. No shell commands run and the process environment stays unchanged.

`parse` and `load` expand `${NAME}` and `${NAME:-default}` using earlier assignments only. An empty string counts as defined. Unresolved names expand to empty text unless a default is present. Bare `$NAME` stays literal. Each parse allows up to 8 MiB of substituted text.

Use single quotes around keys containing spaces. A bare key like `PORT` removes its previous value, while `PORT=` stores an empty string. Use `parse_document(text)?` for both `.values` and the set of bare keys in `.unset`.

Keep secrets out of Git. Run `blood check`, `blood test` and `blood lint` to verify.
