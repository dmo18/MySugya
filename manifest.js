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
    dafRange: { first: "2a", last: "82b" },
    totalDaf: 162,
    dataScript: "modules/kiddushin/learning_data.js",
    dataVersion: "1.0"
  },
  {
    id: "bavakamma",
    title: "Bava Kamma",
    title_he: "בָּבָא קַמָּא",
    seder: "Nezikin",
    dafRange: { first: "42a", last: "61b" },
    totalDaf: 38,
    partial: true,
    runs: [["42a", "44a"], ["45a", "50b"], ["51b", "61b"]],
    dataScript: "modules/bavakamma/learning_data.js",
    dataVersion: "1.0"
  }
];
