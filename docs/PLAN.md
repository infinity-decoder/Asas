# Asas: plan from browser extension to full service

**Status: a proposal for discussion, written on 30 December 2026.** Nothing here is decided. The name rules are the only part with finished code.

## The recommendation

**Put Urdu names on the normal internet, under a domain Asas owns, and make the extension and app optional helpers.** A shop's address then opens in any browser, with ordinary HTTPS, and nobody has to install anything.

An address then looks like `کتاب-گھر.اساس.بازار`, written entirely in Urdu. This is the best form found so far, because the ending `.بازار` ("bazaar") is already official. Asas would buy one name under it and give each shop a name below that. In a local test, Chromium showed the whole address in Urdu and one certificate covered every shop.

The README's design works differently: a visitor needs the Asas extension or app before a name opens. That is the first thing to change, because an address is little use to a shop if its customers cannot open it.

The work then goes in this order:

1. **Name rules.** Built, tested and waiting for review in [pull request 2](https://github.com/infinity-decoder/Asas/pull/2).
2. **A pilot** with about ten real shops, each with a one-page site and a printed card.
3. **The browser extension**, then an Android app if the pilot shows that people want one.
4. **Open registration**, once review, takedown and backups are proven.
5. **The official `.پاکستان` ending** and more of Pakistan's languages.

**The biggest unknown is demand.** No shop owner was asked for this plan, and a shop with a Facebook page or a WhatsApp number may not want another address. The pilot comes early to find out.

## What has to change first

The README's design has three problems, and names on the normal internet avoid all of them.

| Problem | Evidence | Effect on users |
| --- | --- | --- |
| The ending `.پاکستان` already exists | It is on the [Public Suffix List](https://github.com/publicsuffix/list/blob/main/public_suffix_list.dat) as Pakistan's official ending. | One address could open two different sites, one with Asas installed and another without it. |
| A private ending cannot get ordinary certificates | [The rules for certificate authorities](https://github.com/cabforum/servercert/blob/main/docs/BR.md) forbid certificates for names outside the public DNS. | Browsers show a security warning, or every device must trust an authority run by Asas. |
| Every visitor has to install something | In ordinary Chrome, only [three approved extensions](https://github.com/chromium/chromium/blob/main/extensions/common/api/_permission_features.json) can use its DNS feature. Android runs [one VPN at a time](https://github.com/aosp-mirror/platform_frameworks_base/blob/master/core/java/android/net/VpnService.java). | Most customers cannot open the shop's address. The app would also switch off a VPN they already use. |

An extension could send Asas names through a proxy instead, but the certificate problem would remain.

### Which ending to use

Use an Urdu name under `.بازار` as the main address, with a Latin twin that could carry the PAKRoot name. Ask the `.پاکستان` registry at the same time.

| Ending | Example | Opens without installing | Typed on one keyboard | Depends on |
| --- | --- | --- | --- | --- |
| Official `.پاکستان` | `دکان.پاکستان` | Yes | Yes | Its registry. No sign was found that it takes public registrations. |
| **Urdu name under `.بازار`** | `دکان.اساس.بازار` | Yes | Yes | Buying one name. Price and terms still need checking. |
| Latin domain | `دکان.asas.example` | Yes | No | Buying one name. |
| Private ending | `دکان.اساس` | No | Yes | Every visitor installing Asas. |

The word `اساس` uses only two letters, and Arabic and Urdu share both. An Arabic-only letter rule at the registry should therefore not block it. The registry's letter rules apply to the name Asas buys, not to the names Asas creates below it.

The ending `.بازار` has two drawbacks. "Bazaar" suits shops better than schools or clinics, and a registry outside Pakistan sets the price. A second official ending that an Urdu keyboard can type is `.موقع`, Arabic for "site".

## How the whole system fits together

Asas runs one web server and one registry. Everything between them and the visitor is the ordinary internet.

```mermaid
flowchart TB
    subgraph visitors["Visitors"]
        browser["Any browser<br>address typed, tapped or scanned"]
        opener["Opener page<br>search in Urdu, Roman Urdu or by voice"]
        extension["Extension (optional)<br>address-bar search, look-alike check"]
        app["Android app (optional)<br>search, sharing, card scanner"]
    end
    internet["Normal DNS and HTTPS<br>one DNS record and one certificate for every shop"]
    server["Asas web server<br>corrects the spelling, looks up the name,<br>shows the page or forwards to the shop's own site"]
    registry[("Registry: FastAPI and Postgres<br>names and owners, shop pages,<br>public record of changes")]
    owners["Shop owners: sign-up site<br>register, edit the page, print the card"]
    reviewers["Reviewers: review desk<br>look-alikes, reserved names, reports"]
    visitors --> internet --> server
    registry -->|names and pages| server
    owners --> registry
    reviewers --> registry
```

The name rules are shared by every part, so each one gives the same answer.

New shops change only the registry. The DNS record, the certificate and the web server stay as they are.

## The best ideas

**Ideas 1, 6 and 9 would set Asas apart**, because today's browsers and web forms leave those problems open. Ideas 1 to 5 together make a complete pilot.

This is a rough order by value and effort. It is judgement, not measurement.

- **Do first, in the pilot:** ideas 1 to 5.
- **Valuable, but more work:** 6, 9, 10 and 11.
- **Quick extras:** 7 and 8.
- **Not yet:** 12.

| Idea | What people get | What is known so far |
| --- | --- | --- |
| **1. One name for every keyboard** | Arabic letters, vowel marks or any kind of digit still open the right shop. | The rules are built. In a local test, all 11 spellings reached the right site. |
| **2. A page from one form** | Name, hours, phone and photos become a one-page Urdu site with call and WhatsApp buttons. | A sample page works. The font is the heaviest part: 109 KB in Nastaliq, 22 KB in Naskh. |
| **3. Shop card with a QR code** | A printed card for the counter. Customers scan it and type nothing. | Not built yet. |
| **4. Latin twin** | `kitab-ghar` opens the same page as `کتاب-گھر`, for phone calls and English keyboards. | Google's [Dakshina data](https://github.com/google-research-datasets/dakshina) has 25,000 Urdu words with Latin spellings to suggest from. |
| **5. Opener page** | One search box for every phone, iPhones included. It takes Urdu or Roman Urdu at first, and speech later. | Not built yet. Needs no app store. |
| **6. Look-alike warning** | The extension says "this is not the `علی` you saved" before a customer trusts a copy. | In a local test, Chromium showed `علي` and `علی` without any warning. |
| **7. Wrong-keyboard repair** | A name typed with the English keyboard still on is turned into Urdu. | The key maps are [published](https://github.com/unicode-org/cldr/tree/release-43/keyboards/windows). |
| **8. Public record of names** | Every registration, transfer and removal goes into a signed public file, so no owner can be changed quietly. | Not built yet. Needs no blockchain. |
| **9. Urdu address report card** | A public test of which Pakistani sites and apps accept Urdu addresses. | 4 of 11 popular form checkers refused an email address with an Urdu domain. |
| **10. Speak, and get a page** | An owner describes the shop aloud, then checks the page before it goes live. | The open [Whisper](https://github.com/openai/whisper/blob/main/whisper/tokenizer.py) speech model lists Urdu, Sindhi and Pashto. Accuracy is untested. |
| **11. More of Pakistan's languages** | Sindhi, Pashto and others, each with its own letters and a specialist's review. | ICANN's rules already include a Pashto letter list. |
| **12. Registration by WhatsApp** | Sign up in a chat instead of on a website. | Untested. Needs a WhatsApp business account. |

## What each part does

Most of the README's technology stays. The private DNS servers and the VPN app go, because the names no longer need them.

| README's choice | Decision | Reason |
| --- | --- | --- |
| IDNA, Unicode and Punycode | Keep | Built in pull request 2. |
| Python and FastAPI | Keep | Suits the registry, and the name rules are already in Python. |
| WebExtensions | Keep | A helper that finds and checks names. The normal DNS opens them. |
| BIND9 | Later | One DNS record covers every shop, and any DNS provider can host it. |
| `nsupdate` | Later | A new shop is a row in the database, not a DNS change. |
| DoH and DoT resolver | Leave out | Visitors keep the DNS they already have. |
| Android `VpnService` | Leave out | An ordinary app is enough. |

### Name rules

- The Python library decides what each name is. A small JavaScript version for the extension, opener and app must pass the same `vectors.json` examples.
- Next, an Urdu specialist answers the six questions in `idn/RULES.md` (pull request 2), and the letter lists are compared with ICANN's 2026 version.
- The library's messages are in English and need an Urdu translation.

### Registry

- FastAPI and Postgres, with four jobs: check a name, register it, edit its page, and transfer or release it.
- It stores owners, names, pages and a list of every change.
- A name is always in one of five states: free, waiting for review, live, suspended or resting.
- Each standard name can be registered once. A name that looks like an existing one waits for a person, because about one dictionary word in eight looks like another word.
- A released name rests for a fixed time before anyone else can take it.
- Every change also goes into the public record: date, name and action, with no personal details.

### Web server

- One wildcard DNS record and one wildcard certificate cover every shop, so a new shop goes live without touching either.
- On each visit the server corrects the spelling and looks up the name. It then shows the page or forwards to the shop's own site.
- The certificate covers one level only. A city therefore joins the name with a hyphen, as in `کتاب-گھر-لاہور`, not with another dot.
- Pages are plain HTML from a template. A sensible limit is 200 KB before photos, and the Nastaliq font takes 109 KB of that.

### Sign-up site

- One Urdu form, built for phones: choose a name, fill in the shop's details, preview, publish, print the card.
- The name is checked while the owner types. If it is changed or refused, the form says why.
- Owners sign in with a code sent to their phone. The ten pilot shops can do without it, because the team will know them.

### Opener page

- One search box on an ordinary web page, which people can add to their home screen.
- It suggests registered names as people type in Urdu or Roman Urdu.
- It accepts `۔` as the dot. Chromium does not: it refused `دکان۔example۔pk` in a local test.

### Browser extension

- **Address bar:** type `اساس`, a space, then the shop's name. A throwaway extension did this in Chromium without asking for any permission. It also fixed an Arabic letter and turned the space into a hyphen.
- **Button:** an on-screen Urdu keyboard, Roman Urdu suggestions, wrong-keyboard repair and speech.
- **Check this site:** spells out the letters in the current address and warns if it resembles a saved one.
- **Privacy:** it looks at a page only when the person clicks, and never sends browsing history anywhere.
- **Later, as a choice:** automatic warnings on every page, which need a broader permission.
- **Limit:** the address-bar keyword works in Chrome, Edge and Firefox on computers, but [not in Safari or Firefox for Android](https://github.com/mdn/browser-compat-data/blob/main/webextensions/api/omnibox.json).

### Android app

- Build it only if the pilot shows that people want more than the opener page.
- It adds a search box on the home screen, "share to Asas" from other apps, and a scanner for shop cards.
- It is an ordinary app, with no VPN and no change to the phone's network settings.

### Review desk

- A private page lists look-alike names, reserved names and reports from the public.
- One action takes a page offline, and every action is logged with the reviewer's name.

## Security and abuse

**The main danger is fraud, not an attack on DNS.** Every shop shares one parent domain, so a single scam page could get all of them blocked by browsers.

| Risk | Protection | Ready before |
| --- | --- | --- |
| A fake bank, or a copy of another shop | Names of banks, government bodies and phone companies are reserved. Look-alikes wait for a person. Every page has a report link. | Pilot |
| One scam page gets the shared domain blocked | Pages come from fixed templates, with no scripts and no password or card fields. The owner's phone number is checked before a page goes live. | Pilot |
| One shop's page interferes with another's | Owners cannot add their own code. Browsers treat names under one parent as a single site until it joins the Public Suffix List, which [usually declines small projects](https://github.com/publicsuffix/list/wiki/Guidelines). Sign-in runs on a separate domain. | Pilot |
| The certificate's key is stolen | The hosting provider holds the key, or one locked-down server does. The certificate renews automatically. | Pilot |
| The extension leaks what people visit | It checks names on the device, asks for no broad permission, and its code is public. | Extension release |
| An owner's account is stolen | Sign-in codes, a message for every change, and undo. | Open registration |
| An administrator is dishonest or hacked | The public record shows every change. A transfer needs two people. | Open registration |
| The one web server goes down, and every shop with it | Pages are saved as plain files, so they stay up if the registry stops. A check from outside raises an alarm when pages do not open. | Open registration |
| Data is lost or damaged | Daily backups, restored once as a drill before opening. | Open registration |

Legal duties are not covered here. Data protection, and responsibility for what shops publish, need advice from a Pakistani lawyer.

## Build order

The README pilots the system in its last phase. This order moves the pilot to second place, so real shops show what needs fixing before the larger parts are built.

| Stage | Build | Arrange with people | Move on when |
| --- | --- | --- | --- |
| **1. Name rules** (in review now) | Library and command, JavaScript version, messages in Urdu | Choose the ending and the licence. Find an Urdu specialist. | A specialist has answered the six questions and the ending is chosen. |
| **2. Pilot** | Web server, sign-up form, opener page, Latin twins, shop cards | Buy the two domain names. Invite about ten shops. Ask the official registry about access. | Ten shops open on any device and keyboard, and their owners want to keep them. |
| **3. Extension** | Address-bar keyword, Urdu keyboard, look-alike check, and an Android app if the pilot calls for it | Open the browser store accounts. Find first-time users to test it. | A first-time user opens a shop from the address bar without switching keyboards. |
| **4. Open to all** | Review desk, public record, sign-in codes, undo, backups | Publish rules for misuse and disputes. Get legal advice. Name the person who answers reports. | A practice scam page is offline within a day and a backup has been restored. |
| **5. Grow** | Own domains for shops that want one, rule sets for Sindhi, Pashto and others | Agree terms with the official registry. Find a specialist for each language. | |

There are no dates, because they depend on who does the work. The language review and the talks with the official registry can start now and run alongside the code.

### How this changes the README's roadmap

| README phase | In this plan |
| --- | --- |
| 1. Foundation and architecture | Stage 1, almost unchanged. |
| 2. DNS infrastructure | Shrinks to one DNS record, set up for the pilot. |
| 3. Registry and registration | A small version in the pilot. The rest comes in stage 4. |
| 4. User applications | Stage 3, as optional helpers. |
| 5. Security and reliability | Spread over every stage, as the security table shows. |
| 6. Community and collaboration | The language specialist moves to stage 1 and the pilot to stage 2. |

## What to leave out

Each of these sounds useful but adds more risk or work than it removes.

| Leave out | Why |
| --- | --- |
| A private ending, or an Asas copy of `.پاکستان` | Addresses would not open for anyone without Asas. |
| A certificate authority run by Asas | Whoever holds its key could impersonate any website on every device that trusts it. |
| A public DNS resolver | It would see which sites people visit, and it needs protection around the clock. |
| A VPN app | It would replace any VPN the person already runs. Pakistan also licenses VPN providers, and whether that covers an app like this is unclear. |
| Email at Urdu addresses | Every mail server on the way has to support them. |
| Blockchain names | Visitors would still have to install something. |

## Decisions for the project owner

Five decisions hold up the pilot. The ending and the licence are already raised in [issue 1](https://github.com/infinity-decoder/Asas/issues/1).

| Decision | Suggested answer | Needed before |
| --- | --- | --- |
| Which ending? | An Urdu name under `.بازار`, with a Latin twin. Ask about `.پاکستان` at the same time. | Pilot |
| Which licence? | MIT or Apache 2.0. Both allow free reuse, and Apache 2.0 also covers patents. | Pilot |
| Who reviews the Urdu rules? | Someone from the Center for Language Engineering, which the README already names. | Pilot |
| Who owns the domains and answers complaints? | One named person or organisation. | Pilot |
| Who pays? | The pilot needs two domain names and one small server. Open registration adds phone codes and reviewers' time. Prices are not checked yet. | Pilot |
| Are names free? | Free in the pilot. A small yearly fee later would discourage throwaway scam names. | Open registration |
| What is checked about an owner? | A phone number. Do not collect identity card details without legal advice. | Open registration |
| Who settles a dispute over a name? | Two or three named people, with published rules and a way to appeal. | Open registration |

## Evidence and open questions

### Tested on 30 December 2026

Everything ran on one Linux computer with Chromium 159. No domain was registered, and nothing has been tested on a real phone.

- **Name rules:** 178 tests pass on Python 3.10, 3.13 and 3.14. ICANN's checking tool accepted all 104,883 dictionary words and 20,000 random names that the library accepts.
- **All-Urdu address:** one test certificate and one redirect rule took 11 of 11 spellings to the right shop under `اساس.بازار`.
- **Extension keyword:** `کتاب-گھر.اساس.بازار` opened after typing `اساس`, a space and `كتاب گھر`, which has an Arabic letter in it.
- **Form checkers:** yup, zod, ajv-formats and is-email refused `info@دکان.پاکستان` with their default settings. validator, joi, Django, pydantic, email-validator, Python's validators and Chromium accepted it.

### Still to check

- Whether shop owners want an Urdu address at all.
- Price, terms and availability of a name under `.بازار`. [Gandi](https://www.gandi.net/en-US/domain/tld/%D8%A8%D8%A7%D8%B2%D8%A7%D8%B1) has a sales page for the ending.
- Whether the `.پاکستان` registry takes public registrations.
- The Urdu rules, which no language specialist has reviewed yet.
- ICANN's version 4 letter lists, dated August 2026.
- How well speech recognition understands Pakistani speakers.
- What the pilot costs to run.

### Known only from search results

These pages could not be opened while writing this plan. Check them before relying on them.

- [IANA's record for `.بازار`](https://www.iana.org/domains/root/db/xn--mgbab2bd.html): run by CORE Association since 2014.
- [IANA's record for `.پاکستان`](https://www.iana.org/domains/root/db/xn--mgbai9azgqp6j.html): managed by the National Telecommunication Corporation.
- [StatCounter, August 2026](https://gs.statcounter.com/os-market-share/mobile/pakistan): Android has about 91% of Pakistan's mobile use and iOS about 9%.
- [Dawn](https://www.dawn.com/news/1954842): the telecoms authority licenses VPN providers.
- Chrome on Android phones does not run extensions.

### Other sources opened

- [Let's Encrypt](https://github.com/letsencrypt/website/blob/main/content/en/docs/challenge-types.md): one certificate can cover every name below a domain, if a DNS record proves ownership.
- [ICANN's letter rules](https://github.com/icann/lgr-django/tree/master/src/lgr_web/resources/idn_ref/second-level-reference-lgr) for Arabic script, version 3, including the Urdu and Pashto lists.
- [Urduhack's word list](https://github.com/urduhack/urdu-words), the source of the dictionary words.
