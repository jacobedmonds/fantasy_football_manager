package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;
import java.util.Locale;
import java.util.function.Function;
import javafx.animation.PauseTransition;
import javafx.application.Application;
import javafx.application.Platform;
import javafx.beans.property.ReadOnlyStringWrapper;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;
import javafx.collections.transformation.FilteredList;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Scene;
import javafx.scene.control.Alert;
import javafx.scene.control.Button;
import javafx.scene.control.ButtonType;
import javafx.scene.control.ComboBox;
import javafx.scene.control.Label;
import javafx.scene.control.TableColumn;
import javafx.scene.control.TableView;
import javafx.scene.control.TextField;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;

public class FantasyFootballManagerApp extends Application {

  private final ApiClient apiClient = new ApiClient();

  private final BackendService backendService = new BackendService();

  private final Label connectionLabel = new Label("Connecting...");

  private final Label currentPickLabel = new Label("Current pick: —");

  private final Label teamOnClockLabel = new Label("On the clock: —");

  private final Label myNextPickLabel = new Label("Your next pick: —");

  private final ObservableList<PlayerRow> availablePlayers = FXCollections.observableArrayList();

  private final FilteredList<PlayerRow> filteredPlayers =
      new FilteredList<>(availablePlayers, player -> true);

  private final TableView<PlayerRow> playerTable = new TableView<>(filteredPlayers);

  private final ObservableList<DraftPickRow> rosterRows = FXCollections.observableArrayList();

  private final TableView<DraftPickRow> rosterTable = new TableView<>(rosterRows);

  private final ObservableList<DraftPickRow> recentPickRows = FXCollections.observableArrayList();

  private final TableView<DraftPickRow> recentPicksTable = new TableView<>(recentPickRows);

  private final ComboBox<String> rosterTeamFilter = new ComboBox<>();

  private final Label rosterLabel = new Label("Team Roster");

  private final ObservableList<RecommendationRow> recommendationRows =
      FXCollections.observableArrayList();

  private final TableView<RecommendationRow> recommendationTable =
      new TableView<>(recommendationRows);

  private final Label recommendationLabel = new Label("Draft Recommendations");

  private JsonNode latestDraft;

  @Override
  public void start(Stage stage) {
    Thread startupThread =
        new Thread(
            () -> {
              try {
                backendService.start();

                Platform.runLater(() -> confirmDraftReset(true));
              } catch (Exception error) {
                Platform.runLater(() -> showError("Startup failed"));
              }
            });

    startupThread.setDaemon(true);
    startupThread.start();

    Label title = new Label("Fantasy Football Manager");

    title.setStyle("-fx-font-size: 26px;" + "-fx-font-weight: bold;");

    Button refreshButton = new Button("Refresh");

    Button resetDraftButton = new Button("Reset Draft");

    resetDraftButton.setOnAction(event -> confirmDraftReset(false));

    Button settingsButton = new Button("League Settings");

    settingsButton.setOnAction(event -> openLeagueSettings());

    TextField searchField = new TextField();

    searchField.setPromptText("Search player or team");

    ComboBox<String> positionFilter =
        new ComboBox<>(
            FXCollections.observableArrayList("ALL", "QB", "RB", "WR", "TE", "K", "DEF"));

    positionFilter.setValue("ALL");

    searchField
        .textProperty()
        .addListener(
            (observable, oldValue, newValue) ->
                updatePlayerFilter(newValue, positionFilter.getValue()));

    positionFilter
        .valueProperty()
        .addListener(
            (observable, oldValue, newValue) ->
                updatePlayerFilter(searchField.getText(), newValue));

    Button draftButton = new Button("Draft Selected Player");

    draftButton.setOnAction(event -> draftSelectedPlayer());

    Button undoButton = new Button("Undo Last Pick");

    undoButton.setOnAction(event -> undoLatestPick());

    HBox playerControls = new HBox(12, searchField, positionFilter, draftButton, undoButton);

    playerControls.setAlignment(Pos.CENTER_LEFT);

    refreshButton.setOnAction(event -> loadDashboard());

    HBox header =
        new HBox(20, title, connectionLabel, refreshButton, settingsButton, resetDraftButton);

    header.setAlignment(Pos.CENTER_LEFT);

    header.setPadding(new Insets(10));

    VBox draftStatus = new VBox(12, currentPickLabel, teamOnClockLabel, myNextPickLabel);

    draftStatus.setPadding(new Insets(10));

    draftStatus.setStyle("-fx-font-size: 18px;");

    BorderPane root = new BorderPane();

    root.setTop(header);
    Label availableLabel = new Label("Available Players");

    availableLabel.setStyle("-fx-font-size: 18px;" + "-fx-font-weight: bold;");

    rosterLabel.setStyle("-fx-font-size: 18px;" + "-fx-font-weight: bold;");

    Label recentPicksLabel = new Label("Recent Picks");

    recentPicksLabel.setStyle("-fx-font-size: 18px;" + "-fx-font-weight: bold;");

    recommendationLabel.setStyle("-fx-font-size: 18px;" + "-fx-font-weight: bold;");

    rosterTeamFilter.setPromptText("Select team");

    rosterTeamFilter
        .valueProperty()
        .addListener(
            (observable, oldTeam, newTeam) -> {
              if (latestDraft != null && newTeam != null) {
                loadTeamRoster(latestDraft, newTeam);
              }
            });

    HBox rosterHeader = new HBox(12, rosterLabel, rosterTeamFilter);

    rosterHeader.setAlignment(Pos.CENTER_LEFT);

    VBox rosterPanel = new VBox(8, rosterHeader, rosterTable);

    VBox recentPicksPanel = new VBox(8, recentPicksLabel, recentPicksTable);

    rosterPanel.setPrefWidth(470);
    recentPicksPanel.setPrefWidth(470);

    HBox draftPanels = new HBox(16, rosterPanel, recentPicksPanel);

    VBox center =
        new VBox(
            16,
            draftStatus,
            availableLabel,
            playerControls,
            playerTable,
            recommendationLabel,
            recommendationTable,
            draftPanels);

    playerTable.setPrefHeight(350);
    rosterTable.setPrefHeight(220);
    recentPicksTable.setPrefHeight(220);
    recommendationTable.setPrefHeight(240);

    center.setPadding(new Insets(0, 20, 20, 20));

    root.setCenter(center);

    configurePlayerTable();

    configureRosterTable();

    configureRecentPicksTable();

    configureRecommendationTable();

    Scene scene = new Scene(root, 1200, 1000);

    stage.setTitle("Fantasy Football Manager");

    stage.setScene(scene);
    stage.show();

    PauseTransition backendStartup = new PauseTransition(javafx.util.Duration.seconds(1.5));

    backendStartup.setOnFinished(event -> confirmDraftReset(true));

    backendStartup.play();
  }

  private void loadDashboard() {
    connectionLabel.setText("Connecting...");

    connectionLabel.setStyle("-fx-text-fill: #555555;");

    apiClient
        .get("/api/health")
        .thenCompose(health -> apiClient.get("/api/draft"))
        .thenAccept(draft -> Platform.runLater(() -> showDraft(draft)))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Python service " + "unavailable"));

              return null;
            });
  }

  private void openLeagueSettings() {
    connectionLabel.setText("Loading settings...");

    apiClient
        .get("/api/league")
        .thenAccept(
            settings ->
                Platform.runLater(
                    () -> {
                      connectionLabel.setText("Connected");

                      LeagueSettingsDialog dialog = new LeagueSettingsDialog(settings);

                      dialog.showAndWait().ifPresent(request -> saveLeagueSettings(request));
                    }))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Could not load league settings"));

              return null;
            });
  }

  private void saveLeagueSettings(com.fasterxml.jackson.databind.node.ObjectNode request) {

    connectionLabel.setText("Saving settings...");

    apiClient
        .saveLeagueSettings(request)
        .thenAccept(
            saved ->
                Platform.runLater(
                    () -> {
                      connectionLabel.setText("Settings saved");

                      connectionLabel.setStyle("-fx-text-fill: green;");

                      loadDashboard();
                    }))
        .exceptionally(
            error -> {
              Platform.runLater(
                  () -> {
                    Alert alert = new Alert(Alert.AlertType.ERROR);

                    alert.setTitle("Could not save settings");

                    alert.setHeaderText("League settings were not changed");

                    alert.setContentText(
                        "If draft picks already exist, undo "
                            + "them before changing the number "
                            + "of teams or your draft position.");

                    alert.showAndWait();
                    loadDashboard();
                  });

              return null;
            });
  }

  private void showDraft(JsonNode draft) {
    connectionLabel.setText("Connected");

    connectionLabel.setStyle("-fx-text-fill: green;");

    int currentPick = draft.path("current_pick").asInt();

    int currentRound = draft.path("current_round").asInt();

    int pickInRound = draft.path("pick_in_round").asInt();

    String teamOnClock = draft.path("team_on_clock").asText();

    JsonNode nextPickNode = draft.get("my_next_pick");

    String nextPick =
        (nextPickNode == null || nextPickNode.isNull()) ? "Draft complete" : nextPickNode.asText();

    currentPickLabel.setText(
        "Current pick: " + currentPick + "  |  Round " + currentRound + ", pick " + pickInRound);

    teamOnClockLabel.setText("On the clock: " + teamOnClock);

    myNextPickLabel.setText("Your next pick: " + nextPick);

    loadDraftPanels(draft);
    loadAvailablePlayers();
    loadRecommendations();
  }

  private void loadDraftPanels(JsonNode draft) {
    latestDraft = draft;

    String previousSelection = rosterTeamFilter.getValue();

    rosterTeamFilter.getItems().clear();

    for (JsonNode team : draft.path("draft_order")) {
      rosterTeamFilter.getItems().add(team.asText());
    }

    String selectedTeam;

    if (previousSelection != null && rosterTeamFilter.getItems().contains(previousSelection)) {
      selectedTeam = previousSelection;
    } else {
      selectedTeam = draft.path("my_team").asText();
    }

    rosterTeamFilter.setValue(selectedTeam);

    loadTeamRoster(draft, selectedTeam);

    recentPickRows.clear();

    JsonNode picks = draft.path("picks");

    int firstPick = Math.max(0, picks.size() - 10);

    for (int index = picks.size() - 1; index >= firstPick; index--) {
      recentPickRows.add(DraftPickRow.fromJson(picks.get(index)));
    }
  }

  private void loadTeamRoster(JsonNode draft, String teamName) {
    rosterRows.clear();

    for (JsonNode pick : draft.path("picks")) {
      if (teamName.equals(pick.path("drafted_by").asText())) {
        rosterRows.add(DraftPickRow.fromJson(pick));
      }
    }

    rosterLabel.setText(teamName + "'s Roster");
  }

  private void loadAvailablePlayers() {
    apiClient
        .get("/api/players/available?limit=599")
        .thenAccept(
            response ->
                Platform.runLater(
                    () -> {
                      availablePlayers.clear();
                      for (JsonNode player : response.path("players")) {
                        availablePlayers.add(PlayerRow.fromJson(player));
                      }
                    }))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Could not load players"));
              return null;
            });
  }

  private void loadRecommendations() {
    apiClient
        .get("/api/draft/recommendations" + "?limit=10")
        .thenAccept(
            response ->
                Platform.runLater(
                    () -> {
                      recommendationRows.clear();

                      boolean isMyTurn = response.path("is_my_turn").asBoolean(false);

                      if (!isMyTurn) {
                        String teamOnClock = response.path("team_on_clock").asText();

                        int nextPick = response.path("my_next_pick").asInt();

                        recommendationLabel.setText(
                            "Draft Recommendations"
                                + " — "
                                + teamOnClock
                                + " is on the clock; "
                                + "your next pick is "
                                + nextPick);

                        return;
                      }

                      recommendationLabel.setText(
                          "Draft Recommendations" + " — You are on the clock");

                      for (JsonNode recommendation : response.path("recommendations")) {
                        recommendationRows.add(RecommendationRow.fromJson(recommendation));
                      }
                    }))
        .exceptionally(
            error -> {
              Platform.runLater(
                  () -> recommendationLabel.setText("Could not load " + "recommendations"));

              return null;
            });
  }

  private void configureRecommendationTable() {
    recommendationTable
        .getColumns()
        .setAll(
            recommendationColumn("Player", RecommendationRow::name),
            recommendationColumn("Pos", RecommendationRow::position),
            recommendationColumn("Team", RecommendationRow::team),
            recommendationColumn("Score", player -> format(player.score())),
            recommendationColumn("VOR", player -> format(player.vor())),
            recommendationColumn("Need", RecommendationRow::need),
            recommendationColumn("ADP", player -> format(player.consensusAdp())),
            recommendationColumn("Returns?", RecommendationRow::returnStatus),
            recommendationColumn("Review", player -> (player.reviewRequired() ? "REVIEW" : "")));

    recommendationTable.setPlaceholder(
        new Label("Recommendations appear " + "when your team is on the clock"));

    recommendationTable.setColumnResizePolicy(TableView.CONSTRAINED_RESIZE_POLICY_FLEX_LAST_COLUMN);
  }

  private TableColumn<RecommendationRow, String> recommendationColumn(
      String title, Function<RecommendationRow, String> value) {

    TableColumn<RecommendationRow, String> column = new TableColumn<>(title);

    column.setCellValueFactory(cell -> new ReadOnlyStringWrapper(value.apply(cell.getValue())));

    return column;
  }

  private void showError(String message) {
    connectionLabel.setText(message);

    connectionLabel.setStyle("-fx-text-fill: red;");

    currentPickLabel.setText("Current pick: —");

    teamOnClockLabel.setText("On the clock: —");

    myNextPickLabel.setText("Your next pick: —");
  }

  private void configurePlayerTable() {
    playerTable
        .getColumns()
        .setAll(
            stringColumn("Rank", player -> format(player.modelRank())),
            stringColumn("Player", PlayerRow::name),
            stringColumn("Pos", PlayerRow::position),
            stringColumn("Team", PlayerRow::team),
            stringColumn("Tier", player -> format(player.tier())),
            stringColumn("Projected", player -> format(player.projectedPoints())),
            stringColumn("VOR", player -> format(player.vor())),
            stringColumn("ADP", player -> format(player.consensusAdp())),
            stringColumn(
                "Value",
                player -> {
                  if (player.reviewRequired()) {
                    return "REVIEW";
                  }

                  return player.valueLabel();
                }));

    playerTable.setPlaceholder(new Label("No available players"));

    playerTable.setColumnResizePolicy(TableView.CONSTRAINED_RESIZE_POLICY_FLEX_LAST_COLUMN);
  }

  private void configureRosterTable() {
    rosterTable
        .getColumns()
        .setAll(
            draftPickColumn("Player", DraftPickRow::name),
            draftPickColumn("Pos", DraftPickRow::position),
            draftPickColumn("NFL Team", DraftPickRow::nflTeam));

    rosterTable.setPlaceholder(new Label("No players drafted yet"));

    rosterTable.setColumnResizePolicy(TableView.CONSTRAINED_RESIZE_POLICY_FLEX_LAST_COLUMN);
  }

  private void configureRecentPicksTable() {
    recentPicksTable
        .getColumns()
        .setAll(
            draftPickColumn("Pick", pick -> Integer.toString(pick.pickNumber())),
            draftPickColumn("Player", DraftPickRow::name),
            draftPickColumn("Pos", DraftPickRow::position),
            draftPickColumn("Drafted By", DraftPickRow::draftedBy));

    recentPicksTable.setPlaceholder(new Label("No picks recorded yet"));

    recentPicksTable.setColumnResizePolicy(TableView.CONSTRAINED_RESIZE_POLICY_FLEX_LAST_COLUMN);
  }

  private TableColumn<DraftPickRow, String> draftPickColumn(
      String title, Function<DraftPickRow, String> value) {

    TableColumn<DraftPickRow, String> column = new TableColumn<>(title);

    column.setCellValueFactory(cell -> new ReadOnlyStringWrapper(value.apply(cell.getValue())));

    return column;
  }

  private TableColumn<PlayerRow, String> stringColumn(
      String title, Function<PlayerRow, String> value) {

    TableColumn<PlayerRow, String> column = new TableColumn<>(title);

    column.setCellValueFactory(cell -> new ReadOnlyStringWrapper(value.apply(cell.getValue())));

    return column;
  }

  private String format(Number value) {
    if (value == null) {
      return "—";
    }

    if (value instanceof Integer) {
      return Integer.toString(value.intValue());
    }

    return String.format("%.1f", value.doubleValue());
  }

  private void updatePlayerFilter(String searchText, String selectedPosition) {
    String search = searchText.trim().toLowerCase(Locale.ROOT);
    filteredPlayers.setPredicate(
        player -> {
          boolean matchesSearch =
              (search.isEmpty()
                  || player.name().toLowerCase(Locale.ROOT).contains(search)
                  || player.team().toLowerCase(Locale.ROOT).contains(search));
          boolean matchesPosition =
              (selectedPosition == null
                  || selectedPosition.equals("ALL")
                  || player.position().equals(selectedPosition));

          return (matchesSearch && matchesPosition);
        });
  }

  private void draftSelectedPlayer() {
    PlayerRow selected = playerTable.getSelectionModel().getSelectedItem();

    if (selected == null) {
      connectionLabel.setText("Select a player first");

      connectionLabel.setStyle("-fx-text-fill: #b26a00;");

      return;
    }

    connectionLabel.setText("Drafting " + selected.name() + "...");

    apiClient
        .draftPlayer(selected.name())
        .thenAccept(response -> Platform.runLater(this::loadDashboard))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Could not record pick"));

              return null;
            });
  }

  private void undoLatestPick() {
    connectionLabel.setText("Undoing latest pick...");
    apiClient
        .undoLatestPick()
        .thenAccept(response -> Platform.runLater(this::loadDashboard))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Could not undo pick"));

              return null;
            });
  }

  private void confirmDraftReset(boolean startupPrompt) {

    Alert alert = new Alert(Alert.AlertType.CONFIRMATION);

    alert.setTitle("Reset Draft");

    if (startupPrompt) {
      alert.setHeaderText("Start with a fresh draft?");

      alert.setContentText(
          "Choose OK to erase all recorded "
              + "picks and return to pick 1. "
              + "Choose Cancel to continue "
              + "the existing draft.");
    } else {
      alert.setHeaderText("Reset the current draft?");

      alert.setContentText("This will erase every recorded " + "pick and return to pick 1.");
    }

    alert
        .showAndWait()
        .ifPresent(
            button -> {
              if (button == ButtonType.OK) {
                resetDraft();
              } else {
                loadDashboard();
              }
            });
  }

  private void resetDraft() {
    connectionLabel.setText("Resetting draft...");

    apiClient
        .resetDraft()
        .thenAccept(response -> Platform.runLater(this::loadDashboard))
        .exceptionally(
            error -> {
              Platform.runLater(() -> showError("Could not reset draft"));

              return null;
            });
  }

  @Override
  public void stop() {
    backendService.stop();
  }

  public static void main(String[] args) {
    launch(args);
  }
}
