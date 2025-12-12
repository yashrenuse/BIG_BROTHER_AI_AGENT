document.getElementById('scrape-btn').addEventListener('click', function() {
    chrome.tabs.query({ active: true, currentWindow: true }, function(tabs) {
        chrome.tabs.sendMessage(
            tabs[0].id,
            { action: "scrape_jobs" },
            function(response) {
                // After scraping, load and show jobs
                chrome.scripting.executeScript(
                  {
                    target: {tabId: tabs[0].id},
                    func: () => window.localStorage.getItem('scrapedJobs'),
                  },
                  (results) => {
                    let jobs = [];
                    if (results && results[0] && results[0].result) {
                      jobs = JSON.parse(results[0].result);
                    }
                    let ul = document.getElementById('job-list');
                    ul.innerHTML = '';
                    jobs.forEach(job => {
                        let li = document.createElement('li');
                        let a = document.createElement('a');
                        a.href = job.url;
                        a.textContent = job.title;
                        a.target = "_blank";
                        li.appendChild(a);
                        ul.appendChild(li);
                    });
                  }
                );
            }
        );
    });
});
