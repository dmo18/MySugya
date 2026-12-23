const MYSUGYA_MANIFEST = [
  {
    id: "yoma",
    title: "Yoma",
    title_he: "יוֹמָא",
    seder: "Moed",
    dafRange: { first: "2a", last: "88a" },
    totalDaf: 173,
    dataScript: "modules/yoma/learning_data.js",
    dataVersion: "14.32"
  },
  {
    id: "kiddushin",
    title: "Kiddushin",
    title_he: "קִידּוּשִׁין",
    seder: "Nashim",
    dafRange: { first: "2a", last: "74b" },
    totalDaf: 101,
    partial: true,
    runs: [["2a", "11b"], ["22a", "31b"], ["42a", "44b"], ["45b", "46a"], ["47a", "48a"], ["49a", "50b"], ["51b", "52b"], ["53b", "74b"]],
    dataScript: "modules/kiddushin/learning_data.js",
    dataVersion: "1.0"
  }
];
