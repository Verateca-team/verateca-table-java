package com.verateca.table;

/** Smoke checks run with the built library JAR on the class path. */
public final class IngredientIndexCheck {
    private IngredientIndexCheck() {
    }

    public static void main(String[] args) {
        IngredientIndex index = IngredientIndex.load();
        require(index.fullEdition().size() == 312, "full edition count");
        require(index.compactEdition().size() == 111, "compact edition count");
        require(index.fullEdition().stream().map(Ingredient::group).distinct().count() == 9, "group count");
        require(index.compactEdition().equals(index.fullEdition().stream()
                .filter(Ingredient::inCompactEdition).toList()), "compact edition is a subset");

        for (Ingredient row : index.fullEdition()) {
            require(index.findById(row.id()).orElseThrow().equals(row), "ID lookup for " + row.id());
            require(index.findByTableNumber(row.tableNumber()).orElseThrow().equals(row),
                    "tile lookup for " + row.id());
        }

        Ingredient peppermint = index.findById("peppermint").orElseThrow();
        require(peppermint.tableNumber() == 105 && peppermint.name().equals("Peppermint"), "peppermint");
        require(index.searchByName("  PEPPERmInt ").contains(peppermint), "case-insensitive name lookup");
        require(index.searchByName("NAD+ precursors").stream()
                .anyMatch(row -> row.name().equals("NAD+ precursors (NMN, NR)")), "quoted CSV name");
        require(index.findById("unlisted-ingredient").isEmpty(), "missing ID");
        require(index.findByTableNumber(0).isEmpty(), "missing table number");
        require(index.searchByName(" ").isEmpty(), "blank name query");
        require(index.searchByName("unlisted-ingredient").isEmpty(), "missing name");
        System.out.println("Passed: 312 full, 111 compact, nine groups, all ID and tile lookups.");
    }

    private static void require(boolean condition, String check) {
        if (!condition) {
            throw new AssertionError(check);
        }
    }
}
