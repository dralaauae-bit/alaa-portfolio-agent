/**
 * Google Apps Script to populate "Alaa Portfolio Control Center"
 * Paste this in Tools > Script Editor inside the spreadsheet, then run populateAll()
 */

function populateAll() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  ss.setName("Alaa Portfolio Control Center");
  
  setupControlCenter(ss);
  setupDecisionLog(ss);
  setupCatalystsTracker(ss);
  setupCashTracker(ss);
  
  // Remove default Sheet1 if still exists
  try {
    var s = ss.getSheetByName("Sheet1");
    if (s) ss.deleteSheet(s);
  } catch(e) {}
  
  SpreadsheetApp.flush();
  Browser.msgBox("✅ Portfolio Control Center setup complete!");
}

function setupControlCenter(ss) {
  var ws = ss.getSheetByName("Control Center") || ss.insertSheet("Control Center", 0);
  ws.clearContents();
  
  var headers = [
    "#","Ticker","Weight","Entry Low (USD)","Entry High (USD)",
    "Hard Stop (USD)","Target Low (USD)","Target High (USD)",
    "Tranche 1 (AED)","Tranche 2 (AED)","Tranche 3 (AED)",
    "Status","T1 Execution Date","T1 Execution Price",
    "T2 Execution Date","T2 Execution Price",
    "T3 Execution Date","T3 Execution Price",
    "Last Alert Time","Notes"
  ];
  
  var data = [
    [1,"NBIS","12%",195,225,165,390,440,2880,2160,2160,"Pending","","","","","","","",""],
    [2,"ALAB","11%",205,235,175,420,470,2640,1980,1980,"Pending","","","","","","","",""],
    [3,"CCJ","11%",98,112,86,170,190,2640,1980,1980,"Pending","","","","","","","",""],
    [4,"GPCR","8%",34,40,28,75,85,1920,1440,1440,"Pending","","","","","","","",""],
    [5,"RKLB","8%",105,122,92,210,240,1920,1440,1440,"Pending","","","","","","","",""],
    [6,"HOOD","8%",70,82,58,140,155,1920,1440,1440,"Pending","","","","","","","",""],
    [7,"VKTX","7%",28,33,22,60,72,1680,1260,1260,"Pending","","","","","","","",""],
    [8,"OKLO","5%",54,64,45,110,130,1200,900,900,"Pending","","","","","","","",""],
    [9,"POET","5%",13.50,17,11.50,32,38,1200,900,900,"Pending","","","","","","","",""],
    [10,"IONQ","4%",44,52,38,95,105,960,720,720,"Pending","","","","","","","",""]
  ];
  
  ws.getRange(1, 1, 1, headers.length).setValues([headers]);
  ws.getRange(2, 1, data.length, headers.length).setValues(data);
  
  // Format header
  var headerRange = ws.getRange(1, 1, 1, headers.length);
  headerRange.setBackground("#002D5E");
  headerRange.setFontColor("#FFFFFF");
  headerRange.setFontWeight("bold");
  headerRange.setHorizontalAlignment("center");
  
  // Freeze header
  ws.setFrozenRows(1);
  
  // Auto-resize columns
  ws.autoResizeColumns(1, headers.length);
  
  Logger.log("✅ Control Center done");
}

function setupDecisionLog(ss) {
  var ws = ss.getSheetByName("Decision Log") || ss.insertSheet("Decision Log");
  ws.clearContents();
  
  var headers = [
    "Timestamp","Ticker","Alert Type","Price at Alert (USD)",
    "Agent Message","My Decision","Amount Executed (AED)","Reason / Notes"
  ];
  
  ws.getRange(1, 1, 1, headers.length).setValues([headers]);
  
  var headerRange = ws.getRange(1, 1, 1, headers.length);
  headerRange.setBackground("#1E5E1E");
  headerRange.setFontColor("#FFFFFF");
  headerRange.setFontWeight("bold");
  headerRange.setHorizontalAlignment("center");
  
  ws.setFrozenRows(1);
  ws.autoResizeColumns(1, headers.length);
  
  // Add data validation for "My Decision" column (F)
  var rule = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Execute","Ignore","Wait","Partial"], true)
    .build();
  ws.getRange("F2:F1000").setDataValidation(rule);
  
  Logger.log("✅ Decision Log done");
}

function setupCatalystsTracker(ss) {
  var ws = ss.getSheetByName("Catalysts Tracker") || ss.insertSheet("Catalysts Tracker");
  ws.clearContents();
  
  var headers = ["Ticker","Catalyst Description","Expected Date","Status","Decision Rule"];
  
  var data = [
    ["NBIS","Q2 2026 earnings — ARR & Meta delivery update","Aug 2026","Pending","If ARR > $2.5B and Meta on schedule → Add T2"],
    ["ALAB","Q2 2026 earnings — Beat $360M + raise H2 guide","Aug 2026","Pending","If beat + raise → Add T2"],
    ["CCJ","Saskatchewan Key Lake recovery + Q2 earnings","Jul 31, 2026","Pending","If full production restored → Add T2"],
    ["GPCR","ADA Scientific Sessions presentation","Jun 5-9, 2026","Pending","If positive Phase 2 OLE data → Add T2"],
    ["RKLB","Neutron first launch milestone + DoD contracts","Q4 2026","Pending","If Neutron on schedule + new DoD win → Add T2"],
    ["HOOD","Q2 2026 — event contracts growth","Jul 2026","Pending","If event contracts grow >250% YoY → Add T2"],
    ["VKTX","ADA + interim VANQUISH data","Jun 5-9, 2026","Pending","If positive interim → Add T2"],
    ["OKLO","NRC progress + Meta Ohio site progress","Q2/Q3 2026","Pending","If NRC milestone met → Add T2"],
    ["POET","Lumilens revenue recognition + Q2 earnings","Aug 2026","Pending","If revenue recognized → Add T2"],
    ["IONQ","Q2 revenue >= $65M + FY guide intact","Aug 12, 2026","Pending","If beat + guide intact → Add T2"]
  ];
  
  ws.getRange(1, 1, 1, headers.length).setValues([headers]);
  ws.getRange(2, 1, data.length, headers.length).setValues(data);
  
  var headerRange = ws.getRange(1, 1, 1, headers.length);
  headerRange.setBackground("#7B4F00");
  headerRange.setFontColor("#FFFFFF");
  headerRange.setFontWeight("bold");
  headerRange.setHorizontalAlignment("center");
  
  ws.setFrozenRows(1);
  ws.autoResizeColumns(1, headers.length);
  
  // Status validation
  var rule = SpreadsheetApp.newDataValidation()
    .requireValueInList(["Pending","Confirmed","Missed","Partial"], true)
    .build();
  ws.getRange("D2:D20").setDataValidation(rule);
  
  Logger.log("✅ Catalysts Tracker done");
}

function setupCashTracker(ss) {
  var ws = ss.getSheetByName("Cash Position Tracker") || ss.insertSheet("Cash Position Tracker");
  ws.clearContents();
  
  var data = [
    ["CASH POSITION TRACKER", ""],
    ["", ""],
    ["Initial Capital", "60,000 AED"],
    ["Monthly Addition", "4,000 AED"],
    ["", ""],
    ["Total Invested to Date (AED)", "=SUMIF('Decision Log'!F:F,\"Execute\",'Decision Log'!G:G)+SUMIF('Decision Log'!F:F,\"Partial\",'Decision Log'!G:G)"],
    ["Cash Reserve Remaining (AED)", "=60000-B6"],
    ["Cash Reserve %", "=TEXT(B7/60000*100,\"0.0\")&\"%\""],
    ["", ""],
    ["Portfolio Current Value (USD)", ""],
    ["Portfolio Current Value (AED)", "=IF(ISNUMBER(B10),B10*3.67,\"— enter USD value in B10\")"],
    ["", ""],
    ["--- SETTINGS ---", ""],
    ["USD/AED Rate", 3.67],
    ["Cash Reserve Target", "21% minimum"],
    ["Max Single Position", "12% (NBIS)"],
  ];
  
  ws.getRange(1, 1, data.length, 2).setValues(data);
  
  // Title formatting
  ws.getRange("A1:B1").setBackground("#002D5E").setFontColor("#FFFFFF").setFontWeight("bold").setFontSize(14);
  ws.getRange("A3:A16").setFontWeight("bold");
  ws.getRange("B6:B8").setBackground("#E8F5E9");
  ws.getRange("B10:B11").setBackground("#FFF9C4");
  
  ws.autoResizeColumns(1, 2);
  
  Logger.log("✅ Cash Position Tracker done");
}
