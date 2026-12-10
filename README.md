# Verateca Table Ingredient Index

Search the English Verateca Table ingredient index in Java. The full edition contains 312 ingredients in nine groups. The compact edition contains 111 of those ingredients. Each entry has a stable ID, tile number, English name, and group. The index is bundled with the library and works offline.

[Open the interactive Verateca Table](https://verateca.com/ingredients/table) for ingredient profiles, forms, and source references.

## Maven coordinates

Requires Java 17 or newer. The library has no runtime dependencies.

```xml
<dependency>
  <groupId>io.github.verateca-team</groupId>
  <artifactId>verateca-table-index</artifactId>
  <version>1.0.0</version>
</dependency>
```

## Example

```java
import com.verateca.table.IngredientIndex;

var index = IngredientIndex.load();
var peppermint = index.findById("peppermint").orElseThrow();
System.out.println(peppermint.tableNumber()); // 105
System.out.println(index.searchByName("magnesium"));
System.out.println(index.compactEdition().size()); // 111
```

`findByTableNumber(105)` returns the same peppermint entry. `searchByName` matches English names without regard to case. Both edition lists are in tile order.

## Build from source

With Python 3.8+ and a JDK (17 or later), run `python3 build.py`. If the JDK is outside your path, add `--jdk /path/to/jdk`. The build compiles for Java 17, runs checks against the finished library JAR, and produces the library, sources, Javadoc, and Maven metadata under `target/`.

## Data source and reuse

The CSV comes from [Verateca Table General Edition 1.0 on Zenodo](https://doi.org/10.5281/zenodo.24544456). The Java code is available under the [MIT License](LICENSE.md). See [LICENSE-DATA.txt](LICENSE-DATA.txt) for the licensing and attribution of the original index data.
