package com.hypebeast.ffm;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class BackendService {

  private Process process;

  public void start() {
    if (process != null && process.isAlive()) {
      return;
    }

    Path javaAppDirectory = Path.of(System.getProperty("user.dir"));

    Path projectDirectory = javaAppDirectory.getParent();

    Path python = projectDirectory.resolve(".venv/bin/python");

    if (!Files.exists(python)) {
      throw new IllegalStateException("Python environment not found: " + python);
    }

    ProcessBuilder pipelineBuilder = new ProcessBuilder(python.toString(), "run_pipeline.py");

    pipelineBuilder.directory(projectDirectory.toFile());

    pipelineBuilder.redirectErrorStream(true);
    pipelineBuilder.redirectOutput(ProcessBuilder.Redirect.INHERIT);

    try {
      Process pipeline = pipelineBuilder.start();

      int exitCode = pipeline.waitFor();

      if (exitCode != 0) {
        throw new IllegalStateException("Data pipeline failed with exit code " + exitCode);
      }
    } catch (IOException | InterruptedException error) {
      Thread.currentThread().interrupt();

      throw new IllegalStateException("Could not update fantasy data", error);
    }

    ProcessBuilder builder =
        new ProcessBuilder(
            python.toString(),
            "-m",
            "uvicorn",
            "python_engine.api.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8765");

    builder.directory(projectDirectory.toFile());

    builder.redirectErrorStream(true);
    builder.redirectOutput(ProcessBuilder.Redirect.INHERIT);

    try {
      process = builder.start();
    } catch (IOException error) {
      throw new IllegalStateException("Could not start Python service", error);
    }
  }

  public void stop() {
    if (process != null && process.isAlive()) {
      process.destroy();
    }
  }
}
