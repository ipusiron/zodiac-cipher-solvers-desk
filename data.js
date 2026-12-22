// Fixed papers for the practice letters and the finale. No network or run-time shuffle.
// The numbers are the stages. table.js plays the practice letters as PRACTICES = [4, 1, 2, 5]:
// 04 Practice 1 (transposition), 01 Practice 2 (substitution), 02 Practice 3 (homophonic substitution),
// 05 Practice 4 (homophonic substitution and transposition), then 06, the finale (Z340).
// sheet is row-major. order[i] is the zero-based cell read at step i; target is the gap of the peak.
// 01/02 have no order or target: their letters were never moved, so they read across, row by row.
// kind: "sub" (one symbol per letter) or "homo" (several symbols per letter). key: symbol -> letter.
// 01/02: data_js_snippet of ../learning_fix_20261219/round4_ramp/practice_ramp_data.json
// (practice_ramp_calc.py), pasted as it is. ../codex_checks/check.py ramp() checks every number they show.
// 01 uses ten shapes drawn for it and eight ink.js shapes that 05 does not use. 02 uses all 50 symbols of 05
// with the same letters: Practice 4 reads the telegram with the key built in Practice 3.
// 04/05: original practice texts and paths from ../codex_checks/check.py.
// 05 uses variants(..., 50) with fresh labels assigned in first-use order:
// shuffle sorted Z340 IDs except lowercase and "|" with Python Random(140).
// 06: ../data_out/z340_readorder.tsv, checked against ../data_out/z340.json.
// Reconstruction after Oranchak, Blake & Van Eycke, https://arxiv.org/abs/2403.17350
// Word spaces are editorial. Spelling and LIFE IS at steps 301-306 follow the TSV.
window.PAPERS = {
  // Practice 2 (stage 1): one symbol per letter, none of them used by stage 5. q and z as in Z408 (M, D).
  1: {
    kind: "sub", rows: 6, cols: 15,
    sheet: [
      "≈◇✳☂≈⬡⧗☆∞☆⬡⧗♡◇☆",
      "0⬡☂☆♡◇☆⧗☆✳≈⬡z☆☆",
      "☂|[j◇☆⧗☆≈[♡◇☆≈◇",
      "✳☂≈∞☆☆z♡◇☆⌂✳j◇♡",
      "✳⌂✳j◇♡♡◇☆⌂⬡q☂≈⌂",
      "☆☆☂y☆⌂⌂q?|⧗✳☆∞z",
    ].join(""),
    key: {"⬡": "A", "0": "C", "z": "D", "☆": "E", "|": "F", "j": "G", "◇": "H", "✳": "I", "⌂": "L", "q": "M", "∞": "N", "[": "O", "☂": "P", "⧗": "R", "≈": "S", "♡": "T", "y": "W", "?": "Y"},
    text: "Ships are near the cape. There is a deep fog here, so the ships need the light. I light the lamp. Sleep well, my friend.",
  },
  // Practice 3 (stage 2): the key of stage 5, all 50 symbols; LIGHTHOUSE fits row 1 only at symbol 4.
  2: {
    kind: "homo", rows: 9, cols: 15,
    sheet: [
      "_#27>/#_#^Z)*6%",
      "BMK9&U_#*-J<4@S",
      "D3:ESNWAXFAFOZT",
      "+#.;CL>5)G&7>/#",
      "_%#.YR1<(OMA/#+",
      "BK24T8^FY>@6&SD",
      "HC#EPJSN9;OAP>7",
      "Y)GL:V:%#*7R1<Z",
      "U(AY+#.6ZW3>92;",
    ].join(""),
    key: {"B": "A", "J": "A", "L": "A", "R": "A", "V": "B", "-": "C", "K": "D", "*": "E", ".": "E", "2": "E", "4": "E", "@": "E", "D": "E", "E": "E", "N": "E", "8": "F", "/": "G", "F": "G", "#": "H", ">": "I", "A": "I", "7": "L", "Y": "L", "1": "M", "M": "N", "U": "N", "W": "N", "X": "N", "&": "O", "O": "O", "^": "O", "<": "P", "T": "P", "3": "R", "5": "R", "H": "R", ")": "S", "6": "S", "9": "S", ";": "S", "%": "T", "(": "T", "+": "T", "C": "T", "G": "T", "_": "T", "Z": "U", "S": "V", "P": "W", ":": "Y"},
    text: "The lighthouse stands on the cape. Every evening I go up the stairs to light the lamp. Tonight a deep fog lies over the waves, so I will stay by the lamp until the sun rises.",
  },
  4: {
    rows: 7, cols: 13, target: 14,
    order: [
      0, 14, 28, 42, 56, 70, 84, 7, 21, 35, 49, 63, 77,
      78, 1, 15, 29, 43, 57, 71, 85, 8, 22, 36, 50, 64,
      65, 79, 2, 16, 30, 44, 58, 72, 86, 9, 23, 37, 51,
      52, 66, 80, 3, 17, 31, 45, 59, 73, 87, 10, 24, 38,
      39, 53, 67, 81, 4, 18, 32, 46, 60, 74, 88, 11, 25,
      26, 40, 54, 68, 82, 5, 19, 33, 47, 61, 75, 89, 12,
      13, 27, 41, 55, 69, 83, 6, 20, 34, 48, 62, 76, 90,
    ],
    sheet: [
      "TNEENSIIOINWD",
      "THGOOITSSRDTA",
      "THEFTCNICHTEH",
      "EEESOHEGLLEOO",
      "FMRSHREATLEAN",
      "TTOIKIARNHAAD",
      "IHHRSYPPSIENR",
    ].join(""),
    key: {
      "A": "A", "C": "C", "D": "D", "E": "E", "F": "F", "G": "G", "H": "H", "I": "I",
      "K": "K", "L": "L", "M": "M", "N": "N", "O": "O", "P": "P", "R": "R", "S": "S",
      "T": "T", "W": "W", "Y": "Y",
    },
    text: "The ship is heading for a port on the other side of the ocean. In the morning the water is still and the sky is clear.",
  },
  5: {
    rows: 13, cols: 15, target: 17,
    order: [
      0, 17, 34, 51, 68, 85, 102, 119, 121, 138, 155, 172, 189, 11, 28,
      30, 47, 64, 81, 98, 115, 132, 149, 151, 168, 185, 7, 24, 41, 58,
      60, 77, 94, 111, 128, 145, 162, 179, 181, 3, 20, 37, 54, 71, 88,
      90, 107, 124, 141, 158, 175, 192, 14, 16, 33, 50, 67, 84, 101, 118,
      120, 137, 154, 171, 188, 10, 27, 44, 46, 63, 80, 97, 114, 131, 148,
      150, 167, 184, 6, 23, 40, 57, 74, 76, 93, 110, 127, 144, 161, 178,
      180, 2, 19, 36, 53, 70, 87, 104, 106, 123, 140, 157, 174, 191, 13,
      15, 32, 49, 66, 83, 100, 117, 134, 136, 153, 170, 187, 9, 26, 43,
      45, 62, 79, 96, 113, 130, 147, 164, 166, 183, 5, 22, 39, 56, 73,
      75, 92, 109, 126, 143, 160, 177, 194, 1, 18, 35, 52, 69, 86, 103,
      105, 122, 139, 156, 173, 190, 12, 29, 31, 48, 65, 82, 99, 116, 133,
      135, 152, 169, 186, 8, 25, 42, 59, 61, 78, 95, 112, 129, 146, 163,
      165, 182, 4, 21, 38, 55, 72, 89, 91, 108, 125, 142, 159, 176, 193,
    ],
    sheet: [
      "T4LVM-8YVT;GH5>",
      "BF@+Y:L.8OELA1G",
      "*#(MO_*P7VNX(_F",
      "GU9ROL<2_A9EH/P",
      "K*@J)XH775G3A(.",
      "PW>D37BC%BN9D@W",
      "JB*%;UU9F#RW&A3",
      ")C)YD+C%CODN<KM",
      "R-Y##4M&RP#Z666",
      "T&Y.O4&+%)U&NM^",
      "KSJZ^;W^5_PE-;;",
      "><K4-+XE/T(2^X2",
      "K9FB>H.J/W@2637",
    ].join(""),
    key: {
      "#": "H", "%": "T", "&": "O", "(": "T", ")": "S", "*": "E", "+": "T", "-": "C",
      ".": "E", "/": "G", "1": "M", "2": "E", "3": "R", "4": "E", "5": "R", "6": "S",
      "7": "L", "8": "F", "9": "S", ":": "Y", ";": "S", "<": "P", ">": "I", "@": "E",
      "A": "I", "B": "A", "C": "T", "D": "E", "E": "E", "F": "G", "G": "T", "H": "R",
      "J": "A", "K": "D", "L": "A", "M": "N", "N": "E", "O": "O", "P": "W", "R": "A",
      "S": "V", "T": "P", "U": "N", "V": "B", "W": "N", "X": "N", "Y": "L", "Z": "U",
      "^": "O", "_": "T",
    },
    text: "People once sent messages over long distances by wire. A short signal and a long signal sound different. To send a letter the operator taps out a pattern. The space between two letters is longer than the space between two signals in a letter.",
  },
  6: {
    rows: 20, cols: 17, target: 19,
    order: [
      0, 19, 38, 57, 76, 95, 114, 133, 152, 1, 20, 39, 58, 77, 96, 115, 134,
      136, 2, 21, 40, 59, 78, 97, 116, 135, 137, 3, 22, 41, 60, 79, 98, 117,
      119, 138, 4, 23, 42, 61, 80, 99, 118, 120, 139, 5, 24, 43, 62, 81, 100,
      102, 121, 140, 6, 25, 44, 63, 82, 101, 103, 122, 141, 7, 26, 45, 64, 83,
      85, 104, 123, 142, 8, 27, 46, 65, 84, 86, 105, 124, 143, 9, 28, 47, 66,
      68, 87, 106, 125, 144, 10, 29, 48, 67, 69, 88, 107, 126, 145, 11, 30, 49,
      51, 70, 89, 108, 127, 146, 12, 31, 50, 52, 71, 90, 109, 128, 147, 13, 32,
      34, 53, 72, 91, 110, 129, 148, 14, 33, 35, 54, 73, 92, 111, 130, 149, 15,
      17, 36, 55, 74, 93, 112, 131, 150, 16, 18, 37, 56, 75, 94, 113, 132, 151,
      153, 172, 191, 210, 229, 247, 267, 286, 305, 154, 173, 192, 211, 230, 248, 268, 287,
      289, 155, 174, 193, 212, 231, 249, 269, 288, 290, 156, 175, 194, 213, 232, 250, 270,
      272, 291, 157, 176, 195, 214, 233, 251, 271, 273, 292, 158, 177, 196, 215, 234, 252,
      255, 274, 293, 159, 178, 197, 216, 235, 253, 256, 275, 294, 160, 179, 198, 217, 236,
      238, 257, 276, 295, 161, 180, 199, 218, 237, 239, 258, 277, 296, 162, 181, 200, 219,
      221, 240, 259, 278, 297, 163, 182, 201, 220, 222, 254, 260, 279, 298, 183, 202, 204,
      223, 241, 261, 280, 299, 184, 203, 205, 224, 242, 262, 281, 300, 185, 187, 206, 225,
      243, 263, 282, 301, 186, 188, 207, 226, 244, 264, 283, 302, 170, 189, 208, 227, 245,
      265, 284, 303, 171, 190, 209, 228, 246, 266, 285, 304, 164, 165, 166, 167, 168, 169,
      309, 308, 307, 306, 310, 311, 312, 313, 315, 314, 317, 316, 318, 319, 320, 321, 324,
      323, 322, 326, 325, 334, 333, 332, 331, 330, 329, 328, 327, 335, 336, 337, 338, 339,
    ],
    sheet: [
      "HER>pl^VPk|1LTG2d",
      "Np+B(#O%DWY.<*Kf)",
      "By:cM+UZGW()L#zHJ",
      "Spp7^l8*V3pO++RK2",
      "_9M+ztjd|5FP+&4k/",
      "p8R^FlO-*dCkF>2D(",
      "#5+Kq%;2UcXGV.zL|",
      "(G2Jfj#O+_NYz+@L9",
      "d<M+b+ZR2FBcyA64K",
      "-zlUV+^J+Op7<FBy-",
      "U+R/5tE|DYBpbTMKO",
      "2<clRJ|*5T4M.+&BF",
      "z69Sy#+N|5FBc(;8R",
      "lGFN^f524b.cV4t++",
      "yBX1*:49CE>VUZ5-+",
      "|c.3zBK(Op^.fMqG2",
      "RcT+L16C<+FlWB|)L",
      "++)WCzWcPOSHT/()p",
      "|FkdW<7tB_YOB*-Cc",
      ">MDHNpkSzZO8A|K;+",
    ].join(""),
    key: {
      "#": "T", "%": "T", "&": "S", "(": "T", ")": "W", "*": "A", "+": "H", "-": "S",
      ".": "N", "/": "U", "1": "R", "2": "M", "3": "Y", "4": "E", "5": "V", "6": "D",
      "7": "L", "8": "P", "9": "N", ":": "T", ";": "T", "<": "I", ">": "N", "@": "U",
      "A": "D", "B": "E", "C": "Y", "D": "N", "E": "R", "F": "F", "G": "T", "H": "I",
      "J": "S", "K": "A", "L": "G", "M": "O", "N": "E", "O": "A", "P": "I", "R": "O",
      "S": "D", "T": "R", "U": "S", "V": "O", "W": "W", "X": "R", "Y": "N", "Z": "R",
      "^": "O", "_": "B", "b": "E", "c": "E", "d": "L", "f": "B", "j": "P", "k": "I",
      "l": "A", "p": "C", "q": "U", "t": "L", "y": "I", "z": "A", "|": "E",
    },
    text: "I HOPE YOU ARE HAVING LOTS OF FAN IN TRYING TO CATCH ME THAT WASNT ME ON THE TV SHOW WHICH BRINGO UP A POINT ABOUT ME I AM NOT AFRAID OF THE GAS CHAMBER BECAASE IT WILL SEND ME TO PARADLCE ALL THE SOOHER BECAUSE E NOW HAVE ENOUGH SLAVES TO WORV FOR ME WHERE EVERYONE ELSE HAS NOTHING WHEN THEY REACH PARADICE SO THEY ARE AFRAID OF DEATH I AM NOT AFRAID BECAUSE I VNOW THAT MY NEW LIFE IS LIFE WILL BE AN EASY ONE IN PARADICE DEATH",
  },
};
