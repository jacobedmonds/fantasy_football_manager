package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;

public class ApiClient {

  private static final String BASE_URL = "http://127.0.0.1:8765";

  private final HttpClient httpClient =
      HttpClient.newBuilder().version(HttpClient.Version.HTTP_1_1).build();

  private final ObjectMapper objectMapper = new ObjectMapper();

  public CompletableFuture<JsonNode> get(String path) {
    HttpRequest request = HttpRequest.newBuilder().uri(URI.create(BASE_URL + path)).GET().build();

    return send(request);
  }

  public CompletableFuture<JsonNode> draftPlayer(String playerName) {
    ObjectNode body = objectMapper.createObjectNode();

    body.put("player_name", playerName);

    HttpRequest request =
        HttpRequest.newBuilder()
            .uri(URI.create(BASE_URL + "/api/draft/picks"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(body.toString()))
            .build();

    return send(request);
  }

  public CompletableFuture<JsonNode> undoLatestPick() {

    HttpRequest request =
        HttpRequest.newBuilder()
            .uri(URI.create(BASE_URL + "/api/draft/picks/latest"))
            .DELETE()
            .build();

    return send(request);
  }

  public CompletableFuture<JsonNode> saveLeagueSettings(ObjectNode body) {
    HttpRequest request =
        HttpRequest.newBuilder()
            .uri(URI.create(BASE_URL + "/api/league"))
            .header("Content-Type", "application/json")
            .PUT(HttpRequest.BodyPublishers.ofString(body.toString()))
            .build();

    return send(request);
  }

  private CompletableFuture<JsonNode> send(HttpRequest request) {
    return httpClient
        .sendAsync(request, HttpResponse.BodyHandlers.ofString())
        .thenApply(
            response -> {
              if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new CompletionException(
                    new IOException(
                        "API returned HTTP " + response.statusCode() + ": " + response.body()));
              }

              try {
                return objectMapper.readTree(response.body());
              } catch (IOException error) {
                throw new CompletionException(error);
              }
            });
  }

  public CompletableFuture<JsonNode> resetDraft() {
    HttpRequest request =
        HttpRequest.newBuilder()
            .uri(URI.create(BASE_URL + "/api/draft/reset"))
            .POST(HttpRequest.BodyPublishers.noBody())
            .build();
    return send(request);
  }
}
