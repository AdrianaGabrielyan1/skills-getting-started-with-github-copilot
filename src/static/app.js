document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");

  // Function to fetch activities from API
  async function fetchActivities() {
    try {
      const response = await fetch("/activities");
      const activities = await response.json();

      // Clear loading message
      activitiesList.innerHTML = "";

      // Populate activities list
      // Reset activity select options
      activitySelect.innerHTML = '<option value="">-- Select an activity --</option>';

      Object.entries(activities).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";

        const spotsLeft = details.max_participants - details.participants.length;

        activityCard.innerHTML = `
          <h4>${name}</h4>
          <p>${details.description}</p>
          <p><strong>Schedule:</strong> ${details.schedule}</p>
          <p><strong>Availability:</strong> ${spotsLeft} spots left</p>
          <div class="participants-section">
            <h5>Participants</h5>
            <div class="participants-container"></div>
          </div>
        `;

        activitiesList.appendChild(activityCard);

        // Render participants safely and attach remove buttons
        const participants = Array.isArray(details.participants) ? details.participants : [];
        const container = activityCard.querySelector('.participants-container');
        if (participants.length) {
          const ul = document.createElement('ul');
          ul.className = 'participants-list';
          participants.forEach(p => {
            const li = document.createElement('li');
            li.className = 'participant-item';

            const span = document.createElement('span');
            span.className = 'participant-email';
            span.textContent = p;

            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'remove-btn';
            btn.dataset.activity = name;
            btn.dataset.email = p;
            btn.title = 'Remove participant';
            btn.textContent = '✖';

            li.appendChild(span);
            li.appendChild(btn);
            ul.appendChild(li);
          });
          container.appendChild(ul);
        } else {
          container.innerHTML = '<p class="info">No participants yet</p>';
        }

        // Attach click handler for remove button (event delegation)
        activityCard.addEventListener('click', async (e) => {
          if (!e.target.classList.contains('remove-btn')) return;
          const email = e.target.dataset.email;
          const activity = e.target.dataset.activity;
          if (!confirm(`Remove ${email} from ${activity}?`)) return;

          try {
            const resp = await fetch(`/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`, { method: 'DELETE' });
            const result = await resp.json();
            if (resp.ok) {
              messageDiv.textContent = result.message;
              messageDiv.className = 'success';
              messageDiv.classList.remove('hidden');
              // Refresh list to update availability and participants
              fetchActivities();
            } else {
              messageDiv.textContent = result.detail || 'Failed to remove participant';
              messageDiv.className = 'error';
              messageDiv.classList.remove('hidden');
            }

            setTimeout(() => messageDiv.classList.add('hidden'), 4000);
          } catch (err) {
            messageDiv.textContent = 'Failed to remove participant';
            messageDiv.className = 'error';
            messageDiv.classList.remove('hidden');
            console.error('Error removing participant:', err);
          }
        });

        // Add option to select dropdown
        const option = document.createElement("option");
        option.value = name;
        option.textContent = name;
        activitySelect.appendChild(option);
      });
    } catch (error) {
      activitiesList.innerHTML = "<p>Failed to load activities. Please try again later.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  // Handle form submission
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
        }
      );

      const result = await response.json();

      if (response.ok) {
        messageDiv.textContent = result.message;
        messageDiv.className = "success";
        signupForm.reset();
        messageDiv.classList.remove("hidden");
        // Refresh list to update availability and participants
        await fetchActivities();
        // Hide message after 5 seconds (after refresh completes)
        setTimeout(() => {
          messageDiv.classList.add("hidden");
        }, 5000);
      } else {
        messageDiv.textContent = result.detail || "An error occurred";
        messageDiv.className = "error";
        messageDiv.classList.remove("hidden");
        // Hide message after 5 seconds
        setTimeout(() => {
          messageDiv.classList.add("hidden");
        }, 5000);
      }
    } catch (error) {
      messageDiv.textContent = "Failed to sign up. Please try again.";
      messageDiv.className = "error";
      messageDiv.classList.remove("hidden");
      console.error("Error signing up:", error);
    }
  });

  // Initialize app
  fetchActivities();
});
