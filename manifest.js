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
    dafRange: { first: "42a", last: "54b" },
    totalDaf: 26,
    partial: true,
    runs: [["42a", "54b"]],
    dataScript: "modules/kiddushin/learning_data.js",
    dataVersion: "1.0"
  }
];
