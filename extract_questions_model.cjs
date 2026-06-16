const fs = require("fs");
const vm = require("vm");

class TextRun {
  constructor(options) {
    this.options = options;
  }
}

class Paragraph {
  constructor(options) {
    this.options = options;
  }
}

let capturedDocument = null;
class Document {
  constructor(options) {
    this.options = options;
    capturedDocument = this;
  }
}

class Packer {
  static toBuffer() {
    return Promise.resolve(Buffer.from("captured"));
  }
}

async function main() {
  const sourcePath = process.argv[2];
  const outputPath = process.argv[3];
  if (!sourcePath || !outputPath) {
    throw new Error("Usage: node extract_questions_model.cjs SOURCE.js OUTPUT.json");
  }

  const source = fs.readFileSync(sourcePath, "utf8");
  let resolveWrite;
  const writeCompleted = new Promise((resolve) => {
    resolveWrite = resolve;
  });

  const fakeFs = {
    writeFileSync() {
      resolveWrite();
    },
  };

  const sandbox = {
    Buffer,
    Promise,
    console: {
      log() {},
      error: console.error,
    },
    require(name) {
      if (name === "docx") {
        return {
          Document,
          Packer,
          Paragraph,
          TextRun,
          AlignmentType: {
            LEFT: "left",
            CENTER: "center",
            RIGHT: "right",
            JUSTIFIED: "justified",
          },
          HeadingLevel: {},
          LevelFormat: {},
          BorderStyle: { SINGLE: "single" },
        };
      }
      if (name === "fs") {
        return fakeFs;
      }
      throw new Error(`Unsupported module requested by source: ${name}`);
    },
  };

  vm.runInNewContext(source, sandbox, {
    filename: sourcePath,
    timeout: 10000,
  });
  await writeCompleted;

  if (!capturedDocument) {
    throw new Error("The source did not construct a Document.");
  }

  fs.writeFileSync(
    outputPath,
    JSON.stringify(capturedDocument.options, null, 2),
    "utf8",
  );
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
