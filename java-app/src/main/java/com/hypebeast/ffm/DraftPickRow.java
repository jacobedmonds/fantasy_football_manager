package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;

public record DraftPickRow(
    int pickNumber, String name, String position, String nflTeam, String draftedBy) {

  public static DraftPickRow fromJson(JsonNode pick) {
    return new DraftPickRow(
        pick.path("pick_number").asInt(),
        pick.path("name").asText(),
        pick.path("position").asText(),
        pick.path("team").asText(),
        pick.path("drafted_by").asText());
  }
}
