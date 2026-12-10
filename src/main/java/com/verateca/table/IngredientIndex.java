package com.verateca.table;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.function.Function;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/**
 * Read-only queries against the English ingredient index from Verateca Table General Edition 1.0.
 * The index is bundled with the library and can be queried offline.
 */
public final class IngredientIndex {
    private static final String HEADER = "ingredient_id,table_number,name,group,in_short_edition";
    private static final Pattern ROW = Pattern.compile(
            "([^,\"]+),([0-9]+),(?:\"((?:[^\"]|\"\")*)\"|([^,\"]+)),([^,\"]+),([01])");

    private final List<Ingredient> full;
    private final List<Ingredient> compact;
    private final Map<String, Ingredient> byId;
    private final Map<Integer, Ingredient> byNumber;

    private IngredientIndex(List<Ingredient> entries) {
        full = List.copyOf(entries);
        compact = full.stream().filter(Ingredient::inCompactEdition).toList();
        byId = full.stream().collect(Collectors.toUnmodifiableMap(Ingredient::id, Function.identity()));
        byNumber = full.stream()
                .collect(Collectors.toUnmodifiableMap(Ingredient::tableNumber, Function.identity()));
    }

    /**
     * Loads the bundled English ingredient index.
     *
     * @return the complete, immutable General Edition 1.0 index
     * @throws UncheckedIOException if the bundled dataset cannot be read or contains a malformed row
     */
    public static IngredientIndex load() {
        var source = IngredientIndex.class.getResourceAsStream("ingredient-index.csv");
        if (source == null) {
            throw new UncheckedIOException(new IOException("Bundled ingredient index is missing"));
        }

        try (var reader = new BufferedReader(new InputStreamReader(source, StandardCharsets.UTF_8))) {
            if (!HEADER.equals(reader.readLine())) {
                throw new IOException("Unexpected ingredient index header");
            }

            var entries = new ArrayList<Ingredient>();
            String line;
            while ((line = reader.readLine()) != null) {
                var match = ROW.matcher(line);
                if (!match.matches()) {
                    throw new IOException("Invalid ingredient index row at line " + (entries.size() + 2));
                }
                String name = match.group(3) == null ? match.group(4) : match.group(3).replace("\"\"", "\"");
                entries.add(new Ingredient(
                        match.group(1), Integer.parseInt(match.group(2)), name,
                        match.group(5), "1".equals(match.group(6))));
            }
            entries.sort(Comparator.comparingInt(Ingredient::tableNumber));
            return new IngredientIndex(entries);
        } catch (IOException error) {
            throw new UncheckedIOException(error);
        }
    }

    /**
     * Returns the full edition in ascending table-number order.
     *
     * @return the immutable list of 312 ingredients
     */
    public List<Ingredient> fullEdition() {
        return full;
    }

    /**
     * Returns the compact edition in ascending table-number order.
     *
     * @return the immutable list of 111 ingredients
     */
    public List<Ingredient> compactEdition() {
        return compact;
    }

    /**
     * Looks up an ingredient by its exact stable identifier.
     *
     * @param id stable identifier, such as {@code peppermint}
     * @return the matching ingredient, or an empty result if absent
     */
    public Optional<Ingredient> findById(String id) {
        return Optional.ofNullable(byId.get(Objects.requireNonNull(id, "id")));
    }

    /**
     * Looks up an ingredient by the number on its table tile.
     *
     * @param tableNumber table tile number
     * @return the matching ingredient, or an empty result if absent
     */
    public Optional<Ingredient> findByTableNumber(int tableNumber) {
        return Optional.ofNullable(byNumber.get(tableNumber));
    }

    /**
     * Finds English names containing the query, ignoring case and surrounding whitespace.
     *
     * @param query part or all of an English display name
     * @return an immutable list in table order, empty when the query is blank or nothing matches
     */
    public List<Ingredient> searchByName(String query) {
        String normalized = Objects.requireNonNull(query, "query").strip().toLowerCase(Locale.ROOT);
        if (normalized.isEmpty()) {
            return List.of();
        }
        return full.stream()
                .filter(row -> row.name().toLowerCase(Locale.ROOT).contains(normalized))
                .toList();
    }
}
