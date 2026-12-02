/* =====================================================================
   STUDENT-CUSTOMIZATION FILE
   AI-ASSISTED STARTER: this script keeps the website's existing content.
   STUDENT TASK: personalise the values below yourself and be ready to
   explain every value you change to your teacher.
   ===================================================================== */

window.TUNEWAVE_STUDENT_CUSTOMIZATION = {
  // STUDENT EDIT 1: change this heading to describe your project.
  headingFirstLine: "Enter the",
  headingSecondLine: "sound field.",

  // STUDENT EDIT 2: add, remove or rename quick-search topics.
  quickSearches: [
    { label: "Ultra Funk", query: "ultrafunk", style: "chip-purple" },
    { label: "Kesariya", query: "Kesariya", style: "chip-purple" },
    { label: "Dholi Taro Dhol Baaje", query: "Dholi Taro Dhol Baaje", style: "chip-cyan" },
    { label: "Heeriye", query: "Heeriye", style: "chip-pink" },
    { label: "Chaleya", query: "Chaleya", style: "chip-blue" },
    { label: "Shape of You", query: "Shape of You", style: "" },
    { label: "Brazilian Funk", query: "Brazilian Funk", style: "chip-purple" },
    { label: "Phonk", query: "Phonk", style: "chip-purple" },
    { label: "Mandelao", query: "Mandelao", style: "chip-purple" },
    { label: "Gujarati Garba", query: "Gujarati Garba", style: "chip-cyan" },
    { label: "Dandiya Remix", query: "Dandiya Remix", style: "chip-cyan" },
    { label: "Gujarati Folk", query: "Gujarati Folk", style: "chip-pink" },
    { label: "Hindi Songs", query: "Hindi Songs", style: "chip-blue" },
    { label: "Bollywood Instrumental", query: "Bollywood Instrumental", style: "chip-pink" },
    { label: "Hindi Indie Music", query: "Hindi Indie Music", style: "chip-blue" }
  ],

  // STUDENT EDIT 3: keep this as your own approved presentation credit.
  footerCredit: "Kirtan Ka.patel"
};

(function applyStudentCustomContent() {
  const settings = window.TUNEWAVE_STUDENT_CUSTOMIZATION;

  // Update the two-line welcome title without inserting unsafe HTML strings.
  const heading = document.querySelector("#welcome-row h1");
  if (heading && settings) {
    heading.replaceChildren(
      document.createTextNode(settings.headingFirstLine),
      document.createElement("br"),
      document.createElement("span")
    );
    heading.querySelector("span").textContent = settings.headingSecondLine;
  }

  // Build the quick-search buttons from the editable list above.
  const chipArea = document.querySelector(".genre-chips");
  if (chipArea && settings && Array.isArray(settings.quickSearches)) {
    chipArea.replaceChildren();
    settings.quickSearches.forEach(function (item) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn-sm genre-chip " + item.style;
      button.dataset.query = item.query;
      button.textContent = item.label;
      chipArea.appendChild(button);
    });
  }

  // Update only the text inside the existing footer credit.
  const credit = document.querySelector(".site-footer strong");
  if (credit && settings) {
    credit.textContent = settings.footerCredit;
  }
})();
