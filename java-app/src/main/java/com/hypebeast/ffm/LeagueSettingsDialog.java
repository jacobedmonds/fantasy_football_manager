package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.LinkedHashMap;
import java.util.Map;
import javafx.geometry.Insets;
import javafx.scene.control.ButtonType;
import javafx.scene.control.CheckBox;
import javafx.scene.control.Dialog;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;
import javafx.scene.layout.GridPane;

public class LeagueSettingsDialog extends Dialog<ObjectNode> {

  private final ObjectMapper mapper = new ObjectMapper();

  private final TextField leagueName = new TextField();

  private final TextField teamCount = new TextField();

  private final TextField draftPosition = new TextField();

  private final TextField benchSpots = new TextField();

  private final TextField irSpots = new TextField();

  private final Map<String, TextField> starters = new LinkedHashMap<>();

  private final CheckBox flexRb = new CheckBox("RB");

  private final CheckBox flexWr = new CheckBox("WR");

  private final CheckBox flexTe = new CheckBox("TE");

  private final Label validation = new Label();

  public LeagueSettingsDialog(JsonNode settings) {

    setTitle("League Settings");
    setHeaderText("Edit league and roster settings");

    getDialogPane().getButtonTypes().addAll(ButtonType.CANCEL, ButtonType.OK);

    GridPane grid = new GridPane();

    grid.setHgap(12);
    grid.setVgap(10);
    grid.setPadding(new Insets(10));

    int row = 0;

    leagueName.setText(settings.path("league_name").asText());

    teamCount.setText(settings.path("number_of_teams").asText());

    draftPosition.setText(settings.path("draft_slot").asText("1"));

    benchSpots.setText(settings.path("bench_spots").asText());

    irSpots.setText(settings.path("ir_spots").asText());

    grid.addRow(row++, new Label("League name"), leagueName);

    grid.addRow(row++, new Label("Number of teams"), teamCount);

    grid.addRow(row++, new Label("Your draft position"), draftPosition);

    String[] positions = {
      "QB", "RB", "WR", "TE", "FLEX", "K", "DEF",
    };

    for (String position : positions) {
      TextField field = new TextField(settings.path("starters").path(position).asText("0"));

      field.setPrefColumnCount(5);
      starters.put(position, field);

      grid.addRow(row++, new Label(position + " starters"), field);
    }

    grid.addRow(row++, new Label("Bench spots"), benchSpots);

    grid.addRow(row++, new Label("IR spots"), irSpots);

    for (JsonNode position : settings.path("flex_positions")) {

      switch (position.asText()) {
        case "RB" -> flexRb.setSelected(true);

        case "WR" -> flexWr.setSelected(true);

        case "TE" -> flexTe.setSelected(true);

        default -> {}
      }
    }

    grid.addRow(row++, new Label("FLEX eligibility"), flexRb, flexWr, flexTe);

    validation.setStyle("-fx-text-fill: #b00020;");

    grid.add(validation, 0, row, 4, 1);

    getDialogPane().setContent(grid);

    var saveButton = getDialogPane().lookupButton(ButtonType.OK);

    saveButton.addEventFilter(
        javafx.event.ActionEvent.ACTION,
        event -> {
          if (!isValidSettings()) {
            event.consume();
          }
        });

    setResultConverter(button -> button == ButtonType.OK ? buildRequest() : null);
  }

  private boolean isValidSettings() {
    if (leagueName.getText().isBlank()) {
      validation.setText("League name is required.");

      return false;
    }

    try {
      int teams = integer(teamCount);
      int draftSlot = integer(draftPosition);

      if (teams < 2 || teams > 32 || draftSlot < 1 || draftSlot > teams) {

        throw new NumberFormatException();
      }

      if (integer(benchSpots) < 0 || integer(irSpots) < 0) {

        throw new NumberFormatException();
      }

      for (TextField field : starters.values()) {

        int value = integer(field);

        if (value < 0 || value > 20) {
          throw new NumberFormatException();
        }
      }
    } catch (NumberFormatException error) {
      validation.setText("Use whole numbers: teams 2–32 " + "and roster counts 0–20.");

      return false;
    }

    validation.setText(
        "Use whole numbers. Draft position " + "must be between 1 and " + "the number of teams.");
    return true;
  }

  private int integer(TextField field) {
    return Integer.parseInt(field.getText().trim());
  }

  private ObjectNode buildRequest() {
    ObjectNode body = mapper.createObjectNode();

    body.put("league_name", leagueName.getText().trim());

    body.put("number_of_teams", integer(teamCount));

    body.put("draft_slot", integer(draftPosition));

    body.put("bench_spots", integer(benchSpots));

    body.put("ir_spots", integer(irSpots));

    ObjectNode starterNode = body.putObject("starters");

    starters.forEach((position, field) -> starterNode.put(position, integer(field)));

    ArrayNode flex = body.putArray("flex_positions");

    if (flexRb.isSelected()) {
      flex.add("RB");
    }

    if (flexWr.isSelected()) {
      flex.add("WR");
    }

    if (flexTe.isSelected()) {
      flex.add("TE");
    }

    return body;
  }
}
