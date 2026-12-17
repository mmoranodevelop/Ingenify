# Stack cards

Apply one card. The source line says whether the rule comes from the official docs or from common practice. Do not upgrade common practice into an official rule.

## JavaScript

Source. Official ECMAScript modules and Node's test runner docs. Common practice for layout.

Layout. `src/` for application code and `test/` for tests. One module per file.

Architecture. Keep IO at the edge. Pass plain objects into functions that decide.

Style. Imports at the top of the file. Prefer `const`. Do not add TypeScript syntax to a JavaScript file. If the package is new and the host can run TypeScript, use the TypeScript card instead.

Test. `node --test`.

Code. One shape from this card.

```js
function reserve(box, name) {
  if (box.portionsLeft < 1) {
    return { ok: false, reason: "gone" };
  }
  return { ok: true, reservation: { boxId: box.id, name, state: "open" } };
}
```

## TypeScript

Source. Official `tsc` strict mode, and the project rule that imports stay at the top and switches on unions end in a `never` check.

Layout. `src/` for libraries and apps. Tests beside the unit or in `test/`, matching the repo.

Architecture. Parse external JSON at the boundary into a named type. The rest of the program accepts that type. Make illegal states unrepresentable with unions, not with pairs of booleans.

Style. `strict` on. No `any` used to silence the checker. Imports at the top of the file. A switch on a discriminated union has a default that assigns the leftover value to `never`. Named exports.

Test. The runner the repo already uses. If there is none, `node --test` with `tsx` or the compiler the repo already runs. Do not add a second runner.

Code. One shape from this card.

```ts
type ReservationState = "open" | "picked_up" | "missed";

type Reservation = {
  id: string;
  state: ReservationState;
};

function assertNever(state: never): never {
  throw new Error(`unexpected state ${String(state)}`);
}
```

## Angular

Source. Official standalone components, `inject()`, and signals on angular.dev as the current default for new code.

Layout. `src/app/<feature>/` with the component, template, and test together.

Architecture. A feature folder owns its routes and its data access. Shared UI that has no feature knowledge goes in `src/app/ui/`.

Style. Standalone components. Use `inject()` in new code. Use signals for component state. Lazy-load feature routes. Keep templates free of business decisions that belong in the feature model.

Test. `ng test`, or the Vitest setup the repo already has. Do not add both.

Code. One shape from this card.

```ts
type BoxView = { id: string; portionsLeft: number };

export class BoxModel {
  readonly selected = signal<BoxView | null>(null);
}
```

## React

Source. Official React docs for function components and Testing Library's guidance to test behavior.

Layout. A component file next to its test. Colocate styles with the component.

Architecture. State lives in the component that owns the change, or above the ones that read it. Do not store a value in state when it is computed from props.

Style. Function components. An explicit props type. Do not add a class component. Do not fetch in an effect when the framework already has a server or loader path. Use the Next.js card when the app is Next.js.

Test. The repo's runner with React Testing Library. Assert visible text, roles, and callbacks the user can trigger.

Code. One shape from this card.

```tsx
type BoxCardProps = { title: string; portionsLeft: number };

export function BoxCard({ title, portionsLeft }: BoxCardProps) {
  return <p>{title}: {portionsLeft} left</p>;
}
```

## Next.js

Source. Official App Router docs.

Layout. `app/` for routes. `app/api/` only when you still need a route handler. Shared UI in `components/`. Domain types in `lib/` or `src/domain/` if the repo already uses `src`.

Architecture. Server Components are the default. Add `"use client"` only on a component that needs state or browser APIs. Do not import server-only modules into a client file.

Style. Fetch data in the server component that renders it. Keep client components small and pass plain props in.

Test. The repo's unit runner for components, plus the repo's end-to-end runner when one exists. Do not add Playwright and Cypress together.

Code. One shape from this card.

```tsx
export default async function BoxPage({ params }: { params: { id: string } }) {
  const box = await loadBox(params.id);
  return <h1>{box.title}</h1>;
}
```

## Rust

Source. Official Cargo, rustfmt, Clippy, and the `Result` error model in the Rust book.

Layout. A library crate for the domain and a binary crate or `src/main.rs` for the process edge.

Architecture. Library functions return `Result`. They do not panic for input a caller can handle. Parse untrusted bytes at the edge.

Style. `cargo fmt`. No `unwrap` or `expect` on library paths. Modules follow the domain names.

Test. `cargo test` and `cargo clippy -- -D warnings` when the repo already denies warnings. Otherwise `cargo clippy`.

Code. One shape from this card.

```rust
enum Reserve {
    Open { name: String },
    PickedUp,
    Missed,
}

fn reserve(left: u32) -> Result<Reserve, &'static str> {
    if left == 0 {
        return Err("gone");
    }
    Ok(Reserve::Open { name: String::new() })
}
```

## Python

Source. Official `pytest` and packaging.python.org for the `src` layout. Ruff is common practice, not a language requirement.

Layout. `src/<package>/` for an installable package. A single-folder package is acceptable when the repo is already flat. Tests in `tests/`.

Architecture. Type hints on public functions. Parse external data at the boundary. Domain functions do not open network or disk connections.

Style. Format with the formatter the repo already uses. If none, Ruff format. Do not hide IO inside a function whose name sounds like a calculation.

Test. `pytest`.

Code. One shape from this card.

```python
def reserve(portions_left: int, name: str) -> dict[str, str]:
    if portions_left < 1:
        raise ValueError("gone")
    return {"name": name, "state": "open"}
```

## Java

Source. Official Java records, JUnit 5, and the JDK. Gradle or Maven are both official enough. Pick the one the repo uses.

Layout. Feature packages under the root package. Tests mirror the package in `src/test/java`.

Architecture. Records for immutable data. Do not return null from a new API. Throw a specific exception for a failure the caller can handle, or return a sealed result type if the module already does that.

Style. The repo's formatter. If none, the Google Java format is common practice. Label it as such if you add it.

Test. JUnit 5, `./gradlew test` or `mvn test`, matching the build file that exists.

Code. One shape from this card.

```java
public record Reservation(String id, String state) {}
```

## Kotlin

Source. Official Kotlin coding conventions, data classes, and coroutines for suspending IO.

Layout. The same feature packages as the Java card when the build is Gradle.

Architecture. Data classes for values. Coroutines at the IO edge, not inside pure calculations. Do not add `!!` in new code.

Style. Official Kotlin style. Nullability in the type, not in a comment.

Test. JUnit 5 unless the repo already uses another runner. `./gradlew test`.

Code. One shape from this card.

```kotlin
data class Reservation(val id: String, val state: String)
```

## Flutter

Source. Official `flutter test` and `flutter analyze`. Feature folders are common practice.

Layout. `lib/<feature>/` for widgets and the state they need. `test/` mirrors `lib/`.

Architecture. Keep state above the widgets that read it. Use the state library the repo already uses. Do not add a second one. If the app is new, start with widget state and lift it when two widgets need it.

Style. Small widgets. `flutter analyze` clean for the files you touch.

Test. `flutter test` for a widget test that pumps the widget and finds text the user sees.

Code. One shape from this card.

```dart
class BoxCard extends StatelessWidget {
  const BoxCard({required this.title});
  final String title;

  @override
  Widget build(BuildContext context) => Text(title);
}
```

## Electron

Source. Official Electron security guide for `contextIsolation` and disabled `nodeIntegration`.

Layout. `src/main/`, `src/preload/`, and `src/renderer/`.

Architecture. The preload script exposes a small API. The renderer does not receive Node. Main owns files, windows, and OS calls.

Style. The renderer follows the React card or the plain web card the repo already uses. Do not turn on Node in the renderer to save a preload function.

Test. The repo's web runner for the renderer. A main-process test only for behavior you can call without opening a window.

Code. One shape from this card.

```js
contextBridge.exposeInMainWorld("shop", {
  reserve: (id) => ipcRenderer.invoke("reserve", id),
});
```

## Go

Source. Official `gofmt` and the `testing` package. The Go team does not require a universal folder layout. `cmd` plus internal packages is common practice.

Layout. `cmd/<name>/main.go` for the binary. Packages for the domain next to it, or under `internal/` when they must not be imported by other modules.

Architecture. Return errors. Pass `context.Context` as the first parameter of a function that does IO. Do not panic for a request failure.

Style. `gofmt`. Package names are short and singular.

Test. `go test ./...`.

Code. One shape from this card.

```go
func Reserve(left int) error {
    if left < 1 {
        return errors.New("gone")
    }
    return nil
}
```

## Swift

Source. Official Swift Package Manager and XCTest. SwiftUI is the official UI toolkit for new Apple apps. UIKit remains valid when the repo is already UIKit.

Layout. One type a file. SPM target for the domain, app target for the host.

Architecture. The domain target does not import SwiftUI. Views receive values and send actions.

Style. No force unwrap in new code. Prefer `struct` for values.

Test. `swift test` for the package, or Xcode tests for an app target.

Code. One shape from this card.

```swift
struct Reservation {
    var id: String
    var state: String
}
```

## C#

Source. Official SDK-style projects and nullable reference types, which current templates enable.

Layout. One project for the domain, one for the host. Tests in a third project.

Architecture. Records for immutable data. Nullable enabled. Do not return null from a new API that can use a result type or an exception with a clear type.

Style. The repo's `.editorconfig`. File-scoped namespaces when the repo already uses them.

Test. `dotnet test` with xUnit when the repo has no runner yet.

Code. One shape from this card.

```csharp
public sealed record Reservation(string Id, string State);
```

## Vue

Source. Official Vue docs recommend the Composition API for new components. Vite is the common app host. Pinia is optional.

Layout. Single-file components under `src/<feature>/`.

Architecture. Composition API. Add Pinia only when the repo already uses a store, or when state is shared across routes and local state is not enough.

Style. One component a file. Keep side effects in a function the component calls, not scattered in the template.

Test. Vitest and Vue Test Utils when the repo has no runner. Assert rendered text and emitted events.

Code. One shape from this card.

```vue
<script setup>
defineProps({ portionsLeft: { type: Number, required: true } });
</script>
<template><p>{{ portionsLeft }} left</p></template>
```

## Svelte

Source. Official Svelte and SvelteKit docs. SvelteKit is the app framework.

Layout. Routes in `src/routes/`. Shared UI in `src/lib/`.

Architecture. Load data in `load` functions. Components receive the data. Do not fetch in the component when the route can load it.

Style. One component a file. Keep stores for state that outlives one component.

Test. The repo's unit runner. Add Playwright only when the repo already uses it for end-to-end checks.

Code. One shape from this card.

```svelte
<script>
  export let portionsLeft = 0;
</script>
<p>{portionsLeft} left</p>
```

## PHP

Source. Official PSR-4 autoloading. Composer is the official package tool. Laravel conventions apply only inside a Laravel app.

Layout. `src/` for library code, mapped in `composer.json`. Laravel keeps its default `app/` layout when the repo is Laravel.

Architecture. Type new methods. Keep framework request objects at the controller edge.

Style. The repo's formatter. Do not introduce Laravel into a library that is not a Laravel app.

Test. PHPUnit, `vendor/bin/phpunit`.

Code. One shape from this card.

```php
function reserve(int $left, string $name): array {
    if ($left < 1) {
        throw new InvalidArgumentException("gone");
    }
    return ["name" => $name, "state" => "open"];
}
```

## Ruby

Source. Official Bundler. RSpec and Minitest are both common. Use the one the repo has. Rails conventions apply only inside Rails.

Layout. `lib/` for a gem. Rails keeps `app/`.

Architecture. Plain objects for decisions. Controllers and jobs stay thin when the repo is Rails.

Style. The repo's RuboCop config when it exists. Do not add RuboCop and a second linter in the same change.

Test. `bundle exec rspec` or `bundle exec rake test`, matching the repo.

Code. One shape from this card.

```ruby
def reserve(left, name)
  raise ArgumentError, "gone" if left < 1
  { name: name, state: "open" }
end
```
