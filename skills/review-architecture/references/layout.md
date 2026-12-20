# Folder layout

How to judge a repository's folder structure and propose a better one. The aim is a tree that
fits the code's real seams and its size: a newcomer can guess where something lives, and a change
to one concern stays in one place. More structure is not better structure.

## Principles

- **Group what changes together.** "In general, it is a good idea to keep files that often change
  together close to each other. This principle is called 'colocation'." ([React docs,
  File Structure](https://legacy.reactjs.org/docs/faq-structure.html)). Kent C. Dodds states it
  as "Place code as close to where it's relevant as possible"
  ([Colocation](https://kentcdodds.com/blog/colocation)). Tests, styles and the helpers only one
  feature uses belong with that feature.
- **A boundary hides a decision.** Parnas divides a system so that "each module keeps one design
  decision to itself, so a change to that decision reaches no other module"
  ([summary of Parnas 1972](https://synoch.org/readings/parnas-1972-decomposing-modules)). A folder
  earns its place when the rest of the code uses a small part of it and does not need to know the
  rest. Ousterhout's version: a module's interface "should be much simpler than the
  implementation" ([CS190 notes](https://web.stanford.edu/~ouster/cgi-bin/cs190-winter18/lecture.php?topic=modularDesign)).
- **Name a folder for what it provides, not what it contains.** Dave Cheney: "Name your package
  for what it _provides_, not what it _contains_", and avoid `base`, `common` or `util`, whose
  names come from what they hold ([Practical Go](https://dave.cheney.net/practical-go/presentations/qcon-china.html)).
- **Feature or component over technical type, once there are several features.** A tree of
  `controllers/`, `services/`, `models/` makes every feature touch every folder. Grouping by
  feature or component (Simon Brown's
  [package by component](https://simonbrown.je/modular-monolith)) keeps a feature in one place.
  A small app with one or two features is fine by type.
- **Start flat and split when the seams show.** React's docs: "If you feel completely stuck, start
  by keeping all files in a single folder. Eventually it will grow large enough that you will want
  to separate some files from the rest. By that time you'll have enough knowledge to tell which
  files you edit together most often." Google's Go guide: "Consolidated packages are often
  preferred over too many too small packages that fail to stand on their own"
  ([Go best practices](https://google.github.io/styleguide/go/best-practices.html)).
- **Keep it shallow.** React's docs suggest "limiting yourself to a maximum of three or four
  nested folders within a single project", and call it "only a recommendation".

## Signals

These are signals to weigh, not rules. Each one becomes a finding only after the calibration
below, and only with its cost stated: what is hard to find, what change touched too many places,
what import had to work around the tree.

**Too little structure**
- One folder with dozens of files where the families exist only as filename prefixes
  (`attempt_*`, `resource_*`, `poll*`). Each prefix is a folder or module that was never made.
- The code cannot be divided into areas by path. A reviewer or a team splitting the work has to
  cut files by line ranges, or every area needs the same few files.
- Tests in one flat folder while the source is grouped, or the other way round.

**Too much structure**
- Many sibling folders holding one to three files each, especially when most hold one file and
  an index that re-exports it.
- Nesting deeper than three or four levels to reach ordinary code.
- Layers with a single implementation (`interfaces/` plus `impl/`, `ports/` plus one adapter) in a
  codebase that has no second implementation coming.
- A folder per technical type in a codebase of a few dozen files.

**Grab-bag folders**
- `utils/`, `helpers/`, `common/`, `shared/`, `misc/` or `lib/` holding dozens of unrelated
  files. Matti Lehtinen calls these "dunghill directories": "catch-all folders, containing (too)
  many files that are not related to each other"
  ([Dunghill anti-pattern](https://mattilehtinen.com/articles/dunghill-anti-pattern-why-utility-classes-and-modules-smell)).
- Check each file's importers. A helper used by one area moves into that area (Cheney: "move the
  relevant functions into their caller's package"). Helpers used widely split into cohesive,
  named modules (`formatting`, `retry`, `paths`). Files nobody imports are dead code.
- A small repo with one `utils` folder of a handful of cohesive, truly shared helpers is fine.

**Tree and code disagree**
- The folders do not match the clusters in the import graph: two folders that always change
  together, or one folder whose halves never import each other.
- A folder's name no longer describes what is in it.

## Calibrate before judging

- **Size.** A repo with a few dozen source files rarely needs more than one level below the
  source root. A proposal adds a folder only for a family you can name, whose files depend on
  each other more than on the rest. If the proposal has more folders than the code has seams, it
  is overstructured.
- **Framework-imposed layout is given.** Next.js `app/` route segments, Expo Router, Rails,
  Django apps, Android `res/`, Xcode targets and Hugo `content/` dictate folders, and some put
  one to three files in each by design. Those are not findings; review only the code the
  framework leaves to the project.
- **Language rules.** In Go a folder is a package and its import path is API, so many tiny
  packages cost callers, and `internal/` marks what is private. In Python a library's package
  paths are its public import paths. In JavaScript and TypeScript, barrel files can hide how deep
  a tree really is.
- **Project type:**
  - **Library:** separate public from internal. Moving a public path is a breaking change.
  - **CLI:** one module per command or command family, once a command has logic of its own.
    Shared plumbing (output, config, errors) sits beside the commands, not in `utils/`.
  - **Backend:** by domain once there are several domains. A thin layer for transport
    (routes or handlers) is fine.
  - **Client app:** feature folders with their screens, state and tests together. Keep the
    shared design system separate.
  - **Static site:** content paths are URLs, so moving content needs redirects.
  - **Monorepo:** package boundaries are what can be built, versioned or shipped separately.
    Check that each package stands on its own and that nothing reaches into another package's
    internals.

## Measuring

Count before judging. Run these from the repo root, scoped to tracked source files:

- files per folder: `git ls-files <src> | xargs -n1 dirname | sort | uniq -c | sort -rn`
- prefix families in a flat folder: `git ls-files <dir> | xargs -n1 basename | sed 's/[_.-].*//' | sort | uniq -c | sort -rn`
- importers of each file in a grab-bag folder, by area, with the language's import syntax
- folders by depth, and the share of folders holding one to three files

## Proposing a layout

A layout proposal is a design choice for the owner, not a graded finding. Write it only when the
signals above show a real cost. Give two or three alternatives, and always include the smallest
change that removes the worst signal (for example, move single-area helpers into their areas and
group the two largest prefix families). That option guards against overstructuring.

For each alternative:

- the tree, two levels deep, with what goes where
- the signals it removes and the cost it adds
- what it makes easier or harder: finding code, import cycles, test layout, a reader new to the
  repo, where a new feature, command, integration or backend goes, what could ship separately
- the migration: files moved, imports rewritten, public paths changed, and the open branches and
  pull requests it will conflict with
- when to do it: between releases, after open branches merge, or in steps

End with a recommendation and its deciding trade-off. Nothing is moved without the owner's
decision.
