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
    dafRange: { first: "2a", last: "119b" },
    totalDaf: 228,
    partial: true,
    runs: [["2a", "67a"], ["68b", "68b"], ["69b", "78a"], ["79a", "112b"], ["113b", "116b"], ["118a", "118b"], ["119b", "119b"]],
    dataScript: "modules/bavakamma/learning_data.js",
    dataVersion: "1.0"
  }
];
