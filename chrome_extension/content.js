// This runs on every page. We'll just grab all 'job-looking' links and titles
window.scrapeJobs = function() {
    let jobs = [];
    // Example: finds all links with the word 'job' in them
    let links = document.querySelectorAll('a');
    links.forEach(link => {
        if (link.textContent.toLowerCase().includes('job')) {
            jobs.push({
                title: link.textContent.trim(),
                url: link.href
            });
        }
    });
    // Save for popup to access
    window.localStorage.setItem('scrapedJobs', JSON.stringify(jobs));
};

// Listen for popup telling us to scrape
chrome.runtime.onMessage.addListener(
  function(request, sender, sendResponse) {
    if (request.action == "scrape_jobs") {
        window.scrapeJobs();
        sendResponse({status: "done"});
    }
  }
);
