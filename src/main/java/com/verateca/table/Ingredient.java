package com.verateca.table;

/**
 * One entry in the English Verateca Table ingredient index.
 *
 * @param id stable ingredient identifier
 * @param tableNumber number of the ingredient's tile in the table
 * @param name English display name
 * @param group stable ingredient group identifier
 * @param inCompactEdition whether the entry appears in the compact edition
 */
public record Ingredient(
        String id, int tableNumber, String name, String group, boolean inCompactEdition) {
}
