# Install the Pixel Cat GitHub profile

1. Sign into GitHub in your own browser. Create a **public** repository named exactly `Shivam-processing` at https://github.com/new and initialize it with a README. (If it already exists, use that repo.)
2. Copy all contents of this kit to that repository, including the hidden `.github/workflows/profile.yml` file. Replace the placeholder README. Do not add the enclosing `profile-kit` folder.
3. Commit the files to the default branch. Open https://github.com/Shivam-processing and check the Overview tab.
4. Enable Actions if GitHub prompts for it. In the profile repository's Actions tab, select **Refresh profile artwork**, then **Run workflow**. Inspect the run log and the result.
5. The workflow runs daily and creates only bot-authored changes in this profile repo. It uses GitHub's temporary repository-scoped token; do not create or share a personal access token. The workflow requests contents:write in this particular repo because it publishes artwork there. The other API calls only read public data.
6. The initial stat card is a verified sample (12 PRs checked; 3 merged; 7 open), not a lifetime total. The first successful run replaces it with GitHub public search totals. API permission limits or rate limits may prevent a calendar update; in that case the previous valid card remains. There are no fabricated or estimated stats.
7. The tech icons and social badges are rendered using third-party public image services. The header, statistics, daily cat and contribution field are local assets. The large header is static; the tiny pixel mascot blinks.
8. Set your preferred name, bio, photo and social links from https://github.com/settings/profile and choose six pinned projects on your profile. Review every skill and linked project before publishing.

The profile kit is not installed by downloading it. Only commit to your own special profile repository; never copy it into a project repo.
