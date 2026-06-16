const answers = [
  "A", "B", "C", "A", "A", "A", "E", "A", "B", "D",
  "D", "A", "A", "E", "A", "B", "C", "A", "B", "A",
  "C", "C", "A", "B", "B", "D", "A", "B", "D", "C",
  "D", "A", "C", "D", "A",
  "B", "B", "B", "C", "B", "D", "C", "B", "C", "C",
  "E", "C", "D", "C", "C", "C", "D", "D", "C", "C",
  "C", "D", "B", "D", "C", "B", "C", "C", "C", "B",
  "B", "B", "B", "C", "C",
  "E", "E", "E", "E", "E", "A", "E", "E", "A", "E",
  "E", "A", "E", "E", "E", "E", "E", "A", "E", "E",
  "B", "E", "E", "A", "B", "A", "A", "E", "E", "E",
];

export const ANSWER_KEY = Object.fromEntries(
  answers.map((answer, index) => [index + 1, answer]),
);

export const SECTION_RANGES = {
  A: [1, 35],
  B: [36, 70],
  C: [71, 100],
};
