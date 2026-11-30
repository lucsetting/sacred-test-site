/* Perguntas do pedido da Seed de volta, copiadas da Library antiga por
   tools/library-import/refund_flow.py (lá está o que mudou em relação a ela). */
Library.refundFlow = {
 "version": 1,
 "intro": {
  "title": "Your seed, your decision",
  "paragraphs": [
   "{NAME}, your 90-Day Harvest Guarantee is real. For 90 days from your purchase, you can ask for your seed back for any reason, or for no reason. Every cent of your seed is returned, and your Script stays yours.",
   "Before you send your request, we would like to ask you some questions. They help us understand what happened, and they show you what is in your library, in case some of it was never opened. If something went wrong, such as a page that would not open or a part nobody explained, this is where we can fix it.",
   "Answering is your choice. There are more than thirty short questions, and most take one tap. Your answers are saved, so you can stop and come back.",
   "You can skip them at any time. The link \"Skip the questions and send my request\" is on every screen, and your request is treated the same either way."
  ],
  "start": "Begin the questions",
  "skip": "Skip the questions and send my request"
 },
 "sections": [
  {
   "id": "what-happened",
   "title": "First, what happened",
   "steps": [
    {
     "id": "which_products",
     "type": "multi",
     "question": "Which part of your order is this request about?",
     "help": "Tap every one that applies.",
     "options": [
      {
       "value": "time_to_flourish",
       "label": "Time To Flourish (Script and Blueprint)",
       "reply": "This is your Divine Manifestation Script and the Faith & Abundance Blueprint. Whatever you decide, your Script stays yours."
      },
      {
       "value": "key_to_prosperity",
       "label": "The Key to Prosperity",
       "reply": "This is the guide and the 21-Day Practice. We will ask you about them further on."
      },
      {
       "value": "manifestation_club",
       "label": "The Circle (World's Largest Manifestation Club)",
       "reply": "This is the membership billed at $27 every month. If you also want the monthly charge to stop, write that in the box near the end, so we can handle both together."
      },
      {
       "value": "miracle_moment",
       "label": "The Miracle Moment",
       "reply": "This is the 3-minute Activation Audio and the six pieces that come with it. We will ask you about them further on."
      },
      {
       "value": "gnosis_code",
       "label": "The Gnosis Code",
       "reply": "This is the 20-minute guided audio for the evening, with its guides and journal. We will ask you about it further on."
      },
      {
       "value": "abundance_rituals",
       "label": "The Abundance Rituals",
       "reply": "This is the short book of twelve rituals. We will ask you about it further on."
      },
      {
       "value": "not_sure",
       "label": "I am not sure",
       "reply": "That is all right. You do not need to remember any names. We will find your order by your email and see exactly what you have."
      }
     ]
    },
    {
     "id": "main_reason",
     "type": "choice",
     "question": "What is the main reason you are asking for your seed back?",
     "help": "There is no wrong answer here.",
     "options": [
      {
       "value": "access",
       "label": "I could not find or open my materials",
       "reply": "Then you have not had a fair chance to use what you have, and that is ours to fix. Many people tell us they never found their materials. A few screens from now, we will open them with you."
      },
      {
       "value": "confused",
       "label": "I did not understand how to use it",
       "reply": "That is ours to fix, not yours. Many people tell us it was never made clear that the Script is spoken out loud, 7 minutes each morning, for 7 mornings in a row. We will go through it with you, one step at a time."
      },
      {
       "value": "no_change",
       "label": "I tried it and nothing changed",
       "reply": "Thank you for being honest with us. We will not tell you that you did it wrong. We would only like to ask how those mornings went, because the small details matter."
      },
      {
       "value": "need_money",
       "label": "I need the money back right now",
       "reply": "We understand, and there is no shame in it. Your guarantee exists for this, and your Script stays yours either way. You are welcome to tap the skip link on this screen and send your request now."
      },
      {
       "value": "not_meant",
       "label": "I did not mean to buy all of this",
       "reply": "We are sorry. After the first purchase other offers appear, and it is easy to accept one without meaning to. You can keep only what you want and have the seed for the rest returned."
      },
      {
       "value": "changed_mind",
       "label": "I changed my mind",
       "reply": "That is your right, and you owe us no explanation. Since you are here, may we show you what is inside before you decide? Looking costs nothing and changes nothing about your guarantee."
      }
     ]
    },
    {
     "id": "not_meant_which",
     "type": "choice",
     "question": "Which part did you not mean to buy?",
     "options": [
      {
       "value": "extras",
       "label": "The extra products after the first one",
       "reply": "Thank you. In the box near the end, name the ones you did not want, or simply write \"the extras\". We will return the seed for those and leave your first purchase as it is."
      },
      {
       "value": "monthly",
       "label": "The monthly membership, the Circle",
       "reply": "We are sorry that was not clear. The Circle is $27 a month and can be stopped at any time. Write \"stop the Circle\" in the box near the end, and we will handle it with this request."
      },
      {
       "value": "both",
       "label": "Both the extras and the monthly one",
       "reply": "Understood. We will look at your whole order by your email and return the seed for what you did not mean to buy. Your first purchase stays as it is unless you tell us otherwise."
      },
      {
       "value": "unsure",
       "label": "I am not sure what I bought",
       "reply": "That is all right. We will find your order by your email and see exactly what is on it. In the box near the end, you can ask us to send you the list."
      }
     ],
     "showIf": {
      "step": "main_reason",
      "in": [
       "not_meant"
      ]
     }
    },
    {
     "id": "hope",
     "type": "choice",
     "question": "When you planted your seed, what were you hoping for most?",
     "help": "Think back to that day.",
     "options": [
      {
       "value": "peace",
       "label": "Peace, and less worry",
       "reply": "That is a good thing to want. Your Script begins right there: three slow breaths, and then you place the hours of your day in God's hands. It asks for 7 minutes."
      },
      {
       "value": "provision",
       "label": "Help with money and bills",
       "reply": "That worry is heavy, and we will not pretend that a prayer pays a bill. What your Script gives you is a way to begin the day in trust instead of fear. In the part called \"Opening the Doors\", you bring this need to God in your own voice."
      },
      {
       "value": "family",
       "label": "A blessing over my family",
       "reply": "One part of your Script is for exactly this: \"Blessing of the Home and Family\". There you say the name of each person you love, out loud."
      },
      {
       "value": "closer",
       "label": "To feel closer to God",
       "reply": "Then we want the same thing for you. Your Script is not a formula. It is a prayer of faith, spoken with your own voice, with your own name in it."
      },
      {
       "value": "health",
       "label": "Strength in a health struggle",
       "reply": "We are sorry you are carrying that. Your Script has a prayer for your body, your rest and the people who care for you. It walks beside your doctor's care, never in place of it."
      },
      {
       "value": "unsure",
       "label": "I am not sure anymore",
       "reply": "That happens. We buy in a moment of hope, and later the feeling fades. The next questions may help you see whether any of this is still for you."
      }
     ]
    },
    {
     "id": "knew_guarantee",
     "type": "choice",
     "question": "Did you know your guarantee lasts 90 days from the day you bought?",
     "options": [
      {
       "value": "knew",
       "label": "Yes, I knew",
       "reply": "Good. Then you know there is no rush: waiting does not weaken your right. You can ask today or on any other day within your 90 days."
      },
      {
       "value": "hurry",
       "label": "No, I thought I had to hurry",
       "reply": "You do not have to hurry. You have the full 90 days from your purchase. You can try what you have first and still ask later, on any day within that time."
      },
      {
       "value": "afraid_late",
       "label": "I was afraid it was too late",
       "reply": "The 90 days count from the day of your purchase. Within that time your right is whole, and no answer on this form is required for it."
      }
     ]
    }
   ]
  },
  {
   "id": "your-script",
   "title": "Your Divine Manifestation Script",
   "steps": [
    {
     "id": "script_found",
     "type": "choice",
     "question": "Have you opened your Divine Manifestation Script here in the app?",
     "help": "It is the prayer with your name in it.",
     "options": [
      {
       "value": "read",
       "label": "Yes, and I read all of it",
       "reply": "Good. The next questions are about how you prayed it, because reading it and praying it are two different things."
      },
      {
       "value": "glanced",
       "label": "I opened it but did not read it all",
       "reply": "Then most of it is still new to you. The last part, \"Your 7-Minute Ritual\", tells you how to pray it, and it is a good place to start.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "not_found",
       "label": "No, I never found it",
       "reply": "We are sorry, you should not have had to search. The button below opens it now, and this form keeps your place.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "not_yet",
       "label": "No, not yet",
       "reply": "Then the main thing you have is still unopened. It takes about 7 minutes to read. You can look now and come back: this form keeps your place.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      }
     ]
    },
    {
     "id": "script_name",
     "type": "choice",
     "question": "Is your first name written the right way in your Script?",
     "help": "Your name appears many times in the prayer.",
     "options": [
      {
       "value": "right",
       "label": "Yes, it is right",
       "reply": "Good. Each time you say it out loud, you are praying in your own name."
      },
      {
       "value": "wrong",
       "label": "No, it is wrong or misspelled",
       "reply": "We are sorry, that would spoil it for anyone. You can fix it yourself in a moment: at the top of your Script, tap \"Change it\" and write your name the way you like it.",
       "action": {
        "label": "Fix my name now",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "missing",
       "label": "My name is missing",
       "reply": "We are sorry. At the top of your Script there is a box for your first name: type it there and tap \"Put my name on it\". The whole prayer will then carry your name.",
       "action": {
        "label": "Add my name now",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "not_looked",
       "label": "I have not looked",
       "reply": "Take a look when you can. The prayer says your name again and again, and it reads very differently when the name is yours.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      }
     ]
    },
    {
     "id": "script_voice",
     "type": "choice",
     "question": "When you prayed your Script, how did you say it?",
     "options": [
      {
       "value": "aloud",
       "label": "Out loud, in my normal voice",
       "reply": "That is how it is meant to be prayed. Thank you for doing it the full way."
      },
      {
       "value": "softly",
       "label": "Softly, moving my lips",
       "reply": "That counts fully. The ritual says: \"Even softly, but with your lips.\""
      },
      {
       "value": "silent",
       "label": "Silently, with my eyes only",
       "reply": "Thank you for telling us. Many people tell us they read it this way at first. The ritual says \"Reading with your eyes is not enough: your voice matters\", so there is a part of it you have not tried yet."
      },
      {
       "value": "not_yet",
       "label": "I have not prayed it yet",
       "reply": "Then nothing has been tried yet, and nothing has failed. The whole of it is 7 minutes, out loud, in a quiet corner."
      }
     ]
    },
    {
     "id": "silent_reason",
     "type": "choice",
     "question": "What kept you from saying it out loud?",
     "options": [
      {
       "value": "didnt_know",
       "label": "I did not know I should",
       "reply": "That is our fault for not making it plain. It is step three of your ritual: read out loud, even softly, but with your lips."
      },
      {
       "value": "felt_silly",
       "label": "I felt silly speaking alone",
       "reply": "That feeling is natural. Nobody needs to hear you: a whisper is enough, as long as your lips move."
      },
      {
       "value": "overheard",
       "label": "Someone might hear me",
       "reply": "Then pray it softly, behind a closed door, or before the house wakes up. A whisper is enough."
      },
      {
       "value": "weak_voice",
       "label": "My voice is weak or tired",
       "reply": "Then go gently. Your Script says the power is not in your voice, it is in the name of Jesus. Softly is fine, and you may pause whenever you need to."
      }
     ],
     "showIf": {
      "step": "script_voice",
      "in": [
       "silent"
      ]
     }
    },
    {
     "id": "script_mornings",
     "type": "choice",
     "question": "How many mornings in a row have you prayed it?",
     "help": "The ritual asks for 7 mornings in a row.",
     "options": [
      {
       "value": "none",
       "label": "None yet",
       "reply": "Then the first step is small: one morning, 7 minutes. You could do it tomorrow and still ask for your seed back on any day within your 90 days."
      },
      {
       "value": "one",
       "label": "One morning",
       "reply": "One morning is a first look. The Script is meant for a full week of mornings, so six more would show you what it really is. Your right to ask stays whole for all of your 90 days."
      },
      {
       "value": "some",
       "label": "2 to 6 mornings in a row",
       "reply": "You began, and that counts. If the count was broken, the ritual says not to be discouraged and to calmly start counting again. It is not a test you have to pass."
      },
      {
       "value": "gaps",
       "label": "Some mornings, with gaps between",
       "reply": "Life interrupts, and there is no blame in it. The ritual asks for seven mornings in a row, and if one is missed, you calmly begin the count again."
      },
      {
       "value": "seven",
       "label": "All 7 mornings in a row",
       "reply": "You did what was asked, and we respect that. The next questions are only to understand what those mornings were like for you."
      },
      {
       "value": "more",
       "label": "More than 7 mornings",
       "reply": "You gave it a faithful try, and we will not argue with your experience. The next questions are only so we can understand what was missing."
      }
     ]
    },
    {
     "id": "script_when",
     "type": "choice",
     "question": "The ritual asks for the morning, before the news. When have you prayed it?",
     "options": [
      {
       "value": "first",
       "label": "First thing in the morning",
       "reply": "That is the heart of it. The ritual says the first words of the day set the tone for all the others."
      },
      {
       "value": "after_news",
       "label": "In the morning, after news or phone",
       "reply": "That is close. Tomorrow, try it before the news and before the phone, so that it is the first thing you say that day."
      },
      {
       "value": "later",
       "label": "In the afternoon or at night",
       "reply": "Any prayer is good at any hour. Still, this one is meant for the morning, before the day's activities, and that is one small thing left to try."
      },
      {
       "value": "not_yet",
       "label": "I have not prayed it yet",
       "reply": "Then picture it: tomorrow, before the news, 7 minutes in your chair. That is all it asks."
      }
     ]
    },
    {
     "id": "script_prepare",
     "type": "choice",
     "question": "The ritual starts before the first word: a quiet place and three slow breaths. Did you do that?",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I do that part",
       "reply": "Good. You came to the words with a quiet heart, the way the ritual asks."
      },
      {
       "value": "skipped",
       "label": "No, I went straight to the words",
       "reply": "That is easy to do. Next time, give it one minute first: a comfortable chair, your phone on silent, three slow breaths."
      },
      {
       "value": "noisy",
       "label": "My home is rarely quiet",
       "reply": "Many homes are like that. A chair by a window, the porch, or a room with the door closed will do. Seven minutes is short enough to find."
      },
      {
       "value": "didnt_know",
       "label": "I did not know about this part",
       "reply": "Now you do. A quiet corner, a comfortable chair and, if you like, a candle or a cross in front of you. Then three slow breaths before the first word."
      }
     ]
    },
    {
     "id": "script_silence",
     "type": "choice",
     "question": "After the last Amen, the ritual asks for one minute of silence. Have you tried it?",
     "help": "The ritual says: do not ask for anything, just listen.",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I stay silent a moment",
       "reply": "Then you have done the part that is easiest to miss. Thank you."
      },
      {
       "value": "got_up",
       "label": "No, I got up right away",
       "reply": "That is very natural. Next time, stay in your chair for one minute more, ask for nothing, and just listen."
      },
      {
       "value": "didnt_know",
       "label": "I did not know about it",
       "reply": "It is the last step of the ritual, and it is easy to miss. One minute, in silence, asking for nothing: it is one more thing you have not tried yet."
      },
      {
       "value": "not_yet",
       "label": "I have not prayed it yet",
       "reply": "When you do, keep this for the end: one quiet minute after the last Amen."
      }
     ]
    },
    {
     "id": "script_journal",
     "type": "choice",
     "question": "After your Script, do you write the three journal lines?",
     "help": "They are: what you are thankful for, the sentence that touched you most, and your small step of faith for today.",
     "options": [
      {
       "value": "daily",
       "label": "Yes, every time",
       "reply": "Then you have something to read back. After seven days, the ritual invites you to read those lines again from the beginning."
      },
      {
       "value": "sometimes",
       "label": "Sometimes",
       "reply": "Even a few lines are worth keeping. After seven days, read them again from the beginning."
      },
      {
       "value": "no",
       "label": "No, I do not write",
       "reply": "Then this part is still unopened. Any notebook will do: three short lines each morning, and after seven days you read them again from the start. It is a way to notice what would otherwise slip by."
      },
      {
       "value": "didnt_know",
       "label": "I did not know about them",
       "reply": "They are at the very end of your Script, under \"Your Journal\". Three short lines each morning, and any notebook will do."
      }
     ]
    },
    {
     "id": "script_part",
     "type": "choice",
     "question": "Which part of your Script speaks to you most, or might?",
     "options": [
      {
       "value": "identity",
       "label": "Who I Am in God",
       "reply": "That part says you are not a mistake and not an accident, and that God called you by name. It is different to hear it in your own voice."
      },
      {
       "value": "blocks",
       "label": "Breaking the Blocks",
       "reply": "That is where you lay down fear, scarcity, guilt and negative words, one by one, in the name of Jesus. The Script suggests open palms, like someone handing over a heavy load."
      },
      {
       "value": "doors",
       "label": "Opening the Doors",
       "reply": "That is where you bring your needs to the Father: provision, work, home, family and health. It asks for doors that open at the right time, and for eyes that can recognize them."
      },
      {
       "value": "home",
       "label": "Blessing of the Home and Family",
       "reply": "That is where you bless your home and each person you love, by name, with the words of Numbers 6:24-26."
      },
      {
       "value": "seed",
       "label": "The Seed and the Harvest",
       "reply": "That is the part about gratitude. You think of three things to give thanks for, and you choose to sow kindness that day: a kind word, a little of your time, a prayer for someone who is suffering."
      },
      {
       "value": "none",
       "label": "I have not read far enough to say",
       "reply": "That is an honest answer. Each part takes about a minute to read, and one of them may speak to the very thing on your heart.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      }
     ]
    },
    {
     "id": "script_felt",
     "type": "choice",
     "question": "On the mornings you prayed it, what did you notice?",
     "options": [
      {
       "value": "calm",
       "label": "A little more peace",
       "reply": "We are glad. We cannot promise what comes next, and we will not try. That peace is yours, and it took 7 minutes."
      },
      {
       "value": "moved",
       "label": "It moved me",
       "reply": "Thank you for telling us. That is worth keeping in mind as you decide."
      },
      {
       "value": "nothing",
       "label": "Nothing at all",
       "reply": "Thank you for saying it plainly, and we will not tell you to feel something you did not feel. Prayer does not always come with a feeling. If you prayed it out loud for seven mornings and it is not for you, we respect that fully."
      },
      {
       "value": "uneasy",
       "label": "It felt strange to me",
       "reply": "Thank you for telling us. Praying out loud, alone, can feel strange at first. If it was the words themselves that troubled you, please tell us which ones at the end: we read every answer."
      },
      {
       "value": "not_yet",
       "label": "I have not prayed it yet",
       "reply": "Then you do not know yet, and neither do we. One morning would tell you more than this whole form can."
      }
     ]
    },
    {
     "id": "script_paper",
     "type": "choice",
     "question": "Would it help to have your Script on paper?",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I prefer paper",
       "reply": "You can have it. At the top of your Script there is a button, \"Print or save as PDF\". Paper stays open on the table, and it never rings.",
       "action": {
        "label": "Open my Script to print",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "no_printer",
       "label": "Yes, but I have no printer",
       "reply": "A family member, a library or a copy shop can print it for you from that same button. Until then, your Script is always here in the app."
      },
      {
       "value": "screen",
       "label": "No, the screen is fine",
       "reply": "Good. Then your Script is with you wherever your phone is."
      }
     ]
    }
   ]
  },
  {
   "id": "your-blueprint",
   "title": "Your Faith & Abundance Blueprint",
   "steps": [
    {
     "id": "blueprint_opened",
     "type": "choice",
     "question": "Have you opened the Faith & Abundance Blueprint?",
     "help": "It is the 290-page guide that came with your Script.",
     "options": [
      {
       "value": "using",
       "label": "Yes, I am using it",
       "reply": "Good. Then you know it is a companion for a few minutes a day, not a book to finish."
      },
      {
       "value": "looked",
       "label": "I opened it and looked around",
       "reply": "Then you have seen how much is in there. You only ever need one day of it at a time."
      },
      {
       "value": "too_long",
       "label": "I saw 290 pages and closed it",
       "reply": "That is a natural reaction. It is not a book to read from cover to cover: one day is one verse, one prayer, one declaration and a few lines to write. That takes about 7 to 10 minutes.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "Then a large part of what you have is still unopened. Tap the Time To Flourish cover, find the Blueprint and tap \"Read now\". This form keeps your place.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      },
      {
       "value": "didnt_know",
       "label": "I did not know I had it",
       "reply": "You do. It came with your Script: prayers, Scripture and daily declarations for ten areas of your life. It sits in the same place, under the Time To Flourish cover.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      }
     ]
    },
    {
     "id": "blueprint_area",
     "type": "choice",
     "question": "The Blueprint has a chapter for ten areas of life. Which of these weighs on you most?",
     "help": "Six of the ten are listed here.",
     "options": [
      {
       "value": "debt",
       "label": "Money worries and debt",
       "reply": "Chapter 3 is \"Freedom from Lack and Debt\". It has \"A Prayer Before Opening the Mail\" and \"A Prayer When Anxiety Keeps You Awake\". It gives no financial advice, only words for the hard moments."
      },
      {
       "value": "family",
       "label": "My family and grandchildren",
       "reply": "Chapter 6 is \"Family and Relationships\". It has a prayer \"For My Children and Grandchildren\" and one \"For Someone Who Is Far Away\"."
      },
      {
       "value": "health",
       "label": "Health, mine or a loved one's",
       "reply": "Chapter 7 is \"Health, Rest and Well-Being\". It has a prayer \"Before a Doctor's Visit or a Test\" and one \"For a Loved One Who Is Sick\". It walks beside medical care, never in its place."
      },
      {
       "value": "home",
       "label": "My home and feeling secure",
       "reply": "Chapter 5 is \"Home and Stability\". It has a prayer \"To Bless My Home\" and one called \"When I'm Afraid of Losing What I Have\"."
      },
      {
       "value": "past",
       "label": "Fear, guilt or old hurts",
       "reply": "Chapter 8 is \"Blocks Broken and Set Free\". It has prayers \"To Stop Condemning Myself\", \"To Forgive Someone Who Hurt Me\" and \"To Hand Over My Fears\"."
      },
      {
       "value": "peace",
       "label": "Peace and a new season of life",
       "reply": "Chapter 10 is \"Peace, Protection, and New Seasons\". It has a \"Prayer for Peace of Heart\", an \"Evening Prayer\" and a \"Prayer for a New Season\"."
      }
     ]
    },
    {
     "id": "blueprint_ways",
     "type": "choice",
     "question": "Did you know there are two ways to walk through the Blueprint?",
     "help": "A guided 30-day journey through all ten areas, or one single area for seven days.",
     "options": [
      {
       "value": "journey",
       "label": "I am on the 30-day journey",
       "reply": "Good. It is three days in each area, about 7 to 10 minutes a day. If you miss a day, the Blueprint says to simply pick up where you left off."
      },
      {
       "value": "one_area",
       "label": "I would rather stay in one area",
       "reply": "Then do that. Take the area that weighs on you most and stay there for seven days: one passage, one prayer and one declaration each day."
      },
      {
       "value": "neither",
       "label": "I have not started either one",
       "reply": "Then begin with the smaller one. Take the single area you just chose and do only its first day, which is 7 to 10 minutes.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      },
      {
       "value": "didnt_know",
       "label": "I did not know this",
       "reply": "Now you do. If thirty days sounds like too much, choose one area and stay there for a week. The Blueprint offers both ways.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      }
     ]
    },
    {
     "id": "blueprint_day",
     "type": "choice",
     "question": "A Blueprint day is four small steps: read, pray, declare, write. Have you done one full day?",
     "options": [
      {
       "value": "several",
       "label": "Yes, several days",
       "reply": "Then you know the rhythm. Thank you for giving it real time."
      },
      {
       "value": "one",
       "label": "Yes, one day",
       "reply": "Then you know how short it is. The second day asks no more than the first."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "One day is about 7 to 10 minutes. Day 1 is in Chapter 1, \"Faith and Trust\": the Opening and the first passage. You could do it today, and it changes nothing about your guarantee.",
       "action": {
        "label": "Take me to my Blueprint",
        "href": "/app/p/time-to-flourish/"
       }
      },
      {
       "value": "no_write",
       "label": "I read it, but I did not write",
       "reply": "Reading is a good start. The writing is only a few honest lines under the passage, and the Blueprint says these pages are yours."
      }
     ]
    },
    {
     "id": "blueprint_with",
     "type": "choice",
     "question": "The Blueprint can be walked with someone you love. Is there someone you would pray it with?",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I have someone",
       "reply": "Then consider inviting them. The Blueprint suggests it: a husband or wife, a friend, a son or daughter."
      },
      {
       "value": "maybe",
       "label": "Maybe. I had not thought of it",
       "reply": "It is only an idea, and it comes from the Blueprint itself. You can walk this with a husband or wife, a friend, a son or daughter."
      },
      {
       "value": "alone",
       "label": "I prefer to pray alone",
       "reply": "That is a good way too. A quiet corner and your own voice are all it asks."
      },
      {
       "value": "no_one",
       "label": "I have no one right now",
       "reply": "We are sorry, that is a lonely feeling. Chapter 6 has a prayer called \"On Lonely Days\"."
      }
     ]
    }
   ]
  },
  {
   "id": "getting-in",
   "title": "Getting in and finding things",
   "steps": [
    {
     "id": "login_ease",
     "type": "choice",
     "question": "How easy has it been to get into your library?",
     "options": [
      {
       "value": "easy",
       "label": "Easy",
       "reply": "Good. Then the door is open whenever you want it."
      },
      {
       "value": "hard_then_ok",
       "label": "Hard at first, fine now",
       "reply": "We are sorry about the rough start, and we are glad you made it in."
      },
      {
       "value": "still_hard",
       "label": "It is still hard every time",
       "reply": "We are sorry. There is no password to remember: your library opens from the link you received. We can also send you that link again ourselves, if you ask a few screens from now."
      },
      {
       "value": "helper",
       "label": "Someone else opens it for me",
       "reply": "It is good to have that help. If you would like to open it on your own, we can walk you through it by email, one tap at a time."
      }
     ]
    },
    {
     "id": "on_phone",
     "type": "choice",
     "question": "Is the gold book icon on your phone's home screen?",
     "help": "It opens your library with one tap.",
     "options": [
      {
       "value": "yes",
       "label": "Yes, it is there",
       "reply": "Good. Then your Script is one tap away each morning."
      },
      {
       "value": "no",
       "label": "No, I open it another way",
       "reply": "That works too. The icon only saves you the searching, and adding it takes about one minute.",
       "action": {
        "label": "Show me the steps",
        "href": "/app/welcome/install/"
       }
      },
      {
       "value": "tried",
       "label": "I tried and could not do it",
       "reply": "Many people tell us this is the tricky step. On an iPhone it only works in Safari, the blue compass. The guide shows each tap, and we can also walk you through it by email.",
       "action": {
        "label": "Show me the steps",
        "href": "/app/welcome/install/"
       }
      },
      {
       "value": "what",
       "label": "I do not know what that is",
       "reply": "It is a small gold book that sits among your other apps. Tap it and your library opens, with no searching through emails. Adding it takes about one minute.",
       "action": {
        "label": "Show me the steps",
        "href": "/app/welcome/install/"
       }
      }
     ]
    },
    {
     "id": "emails_arrived",
     "type": "choice",
     "question": "Did our emails reach you after your purchase?",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I got them",
       "reply": "Good. From now on you do not need them to get in: everything you have is here in your library."
      },
      {
       "value": "spam",
       "label": "I found them in Spam or Promotions",
       "reply": "We are sorry they were hidden there. You do not need to hunt for them anymore: everything you have is here in your library."
      },
      {
       "value": "no",
       "label": "No, nothing arrived",
       "reply": "Then you were left without directions, and we are sorry. It is worth one look in Spam or Promotions. Either way, everything you have is here in your library now."
      },
      {
       "value": "unsure",
       "label": "I am not sure",
       "reply": "That is all right. Everything those emails pointed to is here in your library now."
      }
     ]
    },
    {
     "id": "first_tap",
     "type": "choice",
     "question": "When your library opens, is it clear what to tap first?",
     "options": [
      {
       "value": "clear",
       "label": "Yes, it is clear",
       "reply": "Good. Then nothing stands between you and your Script but one tap."
      },
      {
       "value": "confusing",
       "label": "No, it confuses me",
       "reply": "Then here is the only thing to remember. Tap the cover that says Time To Flourish, then tap \"Open my Script\". Everything else can wait.",
       "action": {
        "label": "Take me there",
        "href": "/app/p/time-to-flourish/"
       }
      },
      {
       "value": "too_many",
       "label": "There are too many things",
       "reply": "You do not need them all. One thing only: your Script, out loud, in the morning. The rest can stay closed for as long as you like.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "not_looked",
       "label": "I have not really looked",
       "reply": "It is simple. The covers at the top are what you have, and you tap one to open it. Start with Time To Flourish.",
       "action": {
        "label": "Take me there",
        "href": "/app/p/time-to-flourish/"
       }
      }
     ]
    },
    {
     "id": "device",
     "type": "choice",
     "question": "What do you use most to open your library?",
     "help": "This helps us send you the right steps if you ask for help.",
     "options": [
      {
       "value": "iphone",
       "label": "An iPhone",
       "reply": "Thank you. On an iPhone, the library is added to the home screen through Safari, the blue compass."
      },
      {
       "value": "android",
       "label": "An Android phone",
       "reply": "Thank you. On an Android phone, you add it from the three dots at the top of the screen, with \"Add to Home screen\" or \"Install app\"."
      },
      {
       "value": "tablet",
       "label": "A tablet or iPad",
       "reply": "Thank you. The same steps work on a tablet, and the bigger screen can make your Script easier to read."
      },
      {
       "value": "computer",
       "label": "A computer",
       "reply": "Thank you. The library works on a computer too, and the print button is at the top of your Script."
      },
      {
       "value": "unsure",
       "label": "I am not sure what I have",
       "reply": "That is all right. If you ask us for help, we will send the steps for both kinds of phone."
      }
     ]
    }
   ]
  },
  {
   "id": "what-got-in-the-way",
   "title": "What got in the way",
   "steps": [
    {
     "id": "obstacles",
     "type": "multi",
     "question": "What got in the way of using what you have? Tap all that are true.",
     "options": [
      {
       "value": "busy",
       "label": "Life got busy",
       "reply": "That is no failure. Your materials stay in your library, and the ritual says that if you miss a day, you calmly start counting again."
      },
      {
       "value": "unwell",
       "label": "I was sick or caring for someone",
       "reply": "We are sorry, and that comes first, always. When there is a quiet morning again, your Script will be here, and it asks for 7 minutes."
      },
      {
       "value": "doubt",
       "label": "I began to doubt it",
       "reply": "Doubt is honest, and you do not have to settle it today. One way to answer it is to pray the Script out loud for seven mornings and judge for yourself. You can still ask for your seed back on any day within your 90 days."
      },
      {
       "value": "forgot",
       "label": "I forgot I had it",
       "reply": "That happens to all of us. It is here now, one tap away, and the first morning is 7 minutes.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "tech",
       "label": "The phone or the app was too hard",
       "reply": "Then the trouble was the phone, not you and not the prayer. We can walk you through it by email. You can also print your Script and pray from paper."
      },
      {
       "value": "nothing",
       "label": "Nothing. I used it fully",
       "reply": "Thank you. Then your reasons are your own, and we respect them."
      }
     ]
    },
    {
     "id": "expectation",
     "type": "choice",
     "question": "When did you expect to see a change in your life?",
     "options": [
      {
       "value": "days",
       "label": "Within a few days",
       "reply": "We want to be honest with you: nothing here promises a result by a date. It is a daily prayer of faith, meant to open each morning in trust. If you expected something else, tell us at the end in your own words."
      },
      {
       "value": "money_fast",
       "label": "I hoped money would come quickly",
       "reply": "We understand that hope, and we will be honest: nothing here promises money. Your Script and Blueprint are prayer and Scripture, not a financial plan. If you expected something else, tell us at the end in your own words."
      },
      {
       "value": "weeks",
       "label": "Within a few weeks",
       "reply": "That is a fair hope, though we cannot promise what changes or when. What the materials offer is a daily way to pray, and the 30-day journey in the Blueprint gives it a shape."
      },
      {
       "value": "no_date",
       "label": "I had no date in mind",
       "reply": "That is a peaceful way to come to prayer. The ritual calls it a loving appointment with God, not a test you have to pass."
      }
     ]
    },
    {
     "id": "amount_feel",
     "type": "choice",
     "question": "How do you feel now about the amount you planted?",
     "options": [
      {
       "value": "fine",
       "label": "It was fine for me",
       "reply": "Thank you. Then the amount is not what brings you here, and that helps us understand."
      },
      {
       "value": "too_much",
       "label": "It was more than I should have spent",
       "reply": "Thank you for your honesty. If that amount is needed at home, please ask for it back without a second thought. If it was only the surprise of it, you have your full 90 days to see what it is worth to you."
      },
      {
       "value": "extras",
       "label": "The extra offers added up",
       "reply": "That happens, and it can be put right. You can keep the part you use and have the seed for the rest returned. Tell us which in the box near the end."
      },
      {
       "value": "bills",
       "label": "I need it for bills right now",
       "reply": "Then please do not wait on our account. Tap the skip link on this screen and send your request. Your Script stays yours either way."
      }
     ]
    },
    {
     "id": "someone_close",
     "type": "choice",
     "question": "Does someone close to you know about this purchase?",
     "options": [
      {
       "value": "supportive",
       "label": "Yes, and they are fine with it",
       "reply": "That is good to hear. The Blueprint can even be prayed together, if you both wish."
      },
      {
       "value": "against",
       "label": "Yes, and they do not approve",
       "reply": "That is hard, and we will not come between you and your family. It may help to show them the Script itself: a prayer to the Father, in the name of Jesus, with verses from the King James Bible. The decision stays yours."
      },
      {
       "value": "asked",
       "label": "They asked me to get the money back",
       "reply": "Then we understand why you are here, and we will not make it harder. If it keeps peace at home, send your request. Your Script stays yours either way."
      },
      {
       "value": "private",
       "label": "No, I kept it to myself",
       "reply": "That is your right. This is between you and God, and a quiet corner is all it asks."
      }
     ]
    },
    {
     "id": "faith_fit",
     "type": "choice",
     "question": "Does anything in these materials trouble your faith?",
     "options": [
      {
       "value": "no",
       "label": "No, nothing",
       "reply": "Good. These materials are meant to walk beside your Bible and your church, never in their place."
      },
      {
       "value": "word",
       "label": "The word \"manifestation\" bothers me",
       "reply": "That is a fair concern. Here the word has a simple, Christian meaning: asking that God's goodness be made manifest, made visible, in your everyday life. The Blueprint says plainly that it is not a technique for getting things through the power of your thoughts."
      },
      {
       "value": "church",
       "label": "It differs from what my church teaches",
       "reply": "Then please trust your conscience and your pastor or priest. The Blueprint says it does not take the place of your church: it walks alongside it. If it still troubles you, we respect that fully."
      },
      {
       "value": "unsure",
       "label": "I am not sure",
       "reply": "Then read the Script once before you decide. It is a prayer to the Father, in the name of Jesus, with verses from the King James Bible. If something in it troubles you, tell us at the end.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      }
     ]
    }
   ]
  },
  {
   "id": "key-to-prosperity",
   "title": "The Key to Prosperity",
   "product": "key-to-prosperity",
   "steps": [
    {
     "id": "ktp_guide",
     "type": "choice",
     "question": "Have you opened The Key to Prosperity guide?",
     "help": "It is the first of the two files, and the place to start.",
     "options": [
      {
       "value": "reading",
       "label": "Yes, I am reading it",
       "reply": "Good. It is meant to be read slowly, about two parts a week, with a pen in your hand."
      },
      {
       "value": "opened",
       "label": "I opened it, then stopped",
       "reply": "Then you have seen it is a six-part guide. There is no need to finish it quickly: two parts a week is the pace it suggests."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "Then it is still waiting for you. It is a six-part guide to seven Scripture-based principles of abundance, common scarcity patterns and wise money habits."
      },
      {
       "value": "didnt_know",
       "label": "I did not know I had it",
       "reply": "You do. It comes with a guide and a 21-day practice inside."
      }
     ]
    },
    {
     "id": "ktp_day1",
     "type": "choice",
     "question": "Have you done Day 1 of the 21-Day Prosperity Key Practice?",
     "help": "Each day has one verse, one declaration, one simple practice and a few lines to write.",
     "options": [
      {
       "value": "going",
       "label": "Yes, and I am still going",
       "reply": "Good. One page a day, right after your Script, is all it asks."
      },
      {
       "value": "stopped",
       "label": "I started and then stopped",
       "reply": "Then you do not start over. The practice says: if you miss a day, simply continue with the next one."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "Day 1 takes about five to ten minutes, right after your Script. You could do that single page today and judge the rest from there."
      },
      {
       "value": "too_long",
       "label": "21 days feels like too much",
       "reply": "Then think of it as one page, not twenty-one days. Do Day 1 only, and let tomorrow decide for itself."
      }
     ]
    },
    {
     "id": "ktp_why",
     "type": "choice",
     "question": "What made you want this guide in the first place?",
     "options": [
      {
       "value": "not_stay",
       "label": "Money comes, but it does not stay",
       "reply": "That is the very thing this guide looks at: how we think, feel and act about provision. It teaches faith and wise habits, and it promises no financial result."
      },
      {
       "value": "bible",
       "label": "To see what the Bible says of provision",
       "reply": "Then start with the guide itself. It explains seven Scripture-based principles in plain words, and the Bible calls this \"the renewing of your mind\" (Romans 12:2)."
      },
      {
       "value": "daily_page",
       "label": "I like a daily page to follow",
       "reply": "Then the 21-Day Practice is your part: one verse, one declaration, one simple practice and a few lines to write each day."
      },
      {
       "value": "offered",
       "label": "It was offered and I just accepted",
       "reply": "Thank you for saying so. If you did not mean to buy it, tell us at the end and we will return its seed. If you are curious first, the opening part of the guide is a short read."
      }
     ]
    }
   ]
  },
  {
   "id": "the-circle",
   "title": "The Circle",
   "product": "manifestation-club",
   "steps": [
    {
     "id": "circle_audio",
     "type": "choice",
     "question": "Have you pressed play on the Daily Circle Alignment?",
     "help": "It is a 7-minute guided audio for the morning, right after your Script.",
     "options": [
      {
       "value": "often",
       "label": "Yes, most mornings",
       "reply": "Good. That is the whole rhythm of the Circle: your Script, then seven guided minutes."
      },
      {
       "value": "once",
       "label": "Once or twice",
       "reply": "Then you know what it is: be still, give thanks, pray with the Circle, choose one faithful step. It is meant as a daily rhythm more than a single listen."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "Then the heart of your membership has not been heard yet. It is seven guided minutes: be still, give thanks, pray with the Circle and choose one faithful step."
      },
      {
       "value": "didnt_know",
       "label": "I did not know it was there",
       "reply": "It comes with your Circle membership. Seven minutes, right after your Script."
      }
     ]
    },
    {
     "id": "circle_monthly",
     "type": "choice",
     "question": "Did you know the Circle is a membership, billed $27 every month?",
     "options": [
      {
       "value": "knew",
       "label": "Yes, I knew",
       "reply": "Thank you. It can be cancelled at any time, and that stays true."
      },
      {
       "value": "didnt_know",
       "label": "No, I did not know that",
       "reply": "We are sorry that was not clear. It is $27 a month and it can be cancelled at any time. If you want the monthly charge stopped, write that in the box near the end and we will handle both requests together."
      },
      {
       "value": "stop",
       "label": "I knew, and I want it to stop",
       "reply": "Understood. Write \"stop the Circle\" in the box near the end, and we will handle the cancellation along with this request."
      }
     ]
    },
    {
     "id": "circle_wall",
     "type": "choice",
     "question": "Have you seen the Prayer Wall?",
     "help": "Circle members post a prayer request there, and other members tap \"I prayed for this\".",
     "options": [
      {
       "value": "posted",
       "label": "Yes, and I posted a request",
       "reply": "Then others in the app have been able to pray over what you shared. Placing a request is something only Circle members can do."
      },
      {
       "value": "read",
       "label": "Yes, I read and prayed for others",
       "reply": "Thank you for praying for them."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "That is all right. The Prayer Wall is not part of this library."
      }
     ]
    }
   ]
  },
  {
   "id": "miracle-moment",
   "title": "The Miracle Moment",
   "product": "miracle-moment",
   "steps": [
    {
     "id": "mm_audio",
     "type": "choice",
     "question": "Have you played the 3-minute Activation Audio before your Script?",
     "options": [
      {
       "value": "mornings",
       "label": "Yes, most mornings",
       "reply": "Good. Three minutes to become still, then seven minutes to speak your Script. That is the whole idea."
      },
      {
       "value": "once",
       "label": "Once or twice",
       "reply": "Then you know how short it is. It is meant to come first each morning: three guided minutes, eyes closed, right before your Script."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "It takes just 3 minutes: slow breathing and thanksgiving, eyes closed. When it ends, you stay in that calm and speak your Script out loud."
      },
      {
       "value": "order",
       "label": "I did not know it comes first",
       "reply": "It does. Press play, sit in your quiet corner for three minutes, then speak your Script. It prepares the ground for your Script and never replaces it."
      }
     ]
    },
    {
     "id": "mm_pieces",
     "type": "multi",
     "question": "Which of the other pieces have you opened?",
     "help": "Tap any you have opened.",
     "options": [
      {
       "value": "program",
       "label": "The Miracle Moment Program",
       "reply": "That is the guide to the four steps, with a 30-day plan and a tracker."
      },
      {
       "value": "peace",
       "label": "The Peace Invocation",
       "reply": "That is a one-minute prayer on the breath, with words from the Psalms, for anxious moments. Never use it while driving."
      },
      {
       "value": "secret",
       "label": "The Secret Advantage",
       "reply": "That is a five-step written process, built around one simple question, for bringing a problem to God."
      },
      {
       "value": "creator",
       "label": "The Creator Conversation Method",
       "reply": "That is six steps of listening prayer with pen and notebook, plus a 7-day starter journal."
      },
      {
       "value": "money",
       "label": "Money Miracle",
       "reply": "That is a guide to searching official, free databases for unclaimed money in your name. It makes no promise that you will find any."
      },
      {
       "value": "none",
       "label": "None of them yet",
       "reply": "Then there is more in it than you have seen. If you open only one, make it the Peace Invocation: one minute, for the moments when worry rises."
      }
     ]
    },
    {
     "id": "mm_too_much",
     "type": "choice",
     "question": "The Miracle Moment has seven pieces. Did it feel like too much?",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I did not know where to start",
       "reply": "Then use only one: the 3-minute audio, before your Script. The other six can stay closed, and nothing is lost by leaving them for later."
      },
      {
       "value": "audio_only",
       "label": "I only wanted the audio",
       "reply": "Then let the audio be the whole product for you. Three minutes each morning, and the rest is there only if you ever want it."
      },
      {
       "value": "no",
       "label": "No, it was fine",
       "reply": "Good. Then you can take the pieces in your own order, at your own pace."
      },
      {
       "value": "not_meant",
       "label": "I did not mean to buy it",
       "reply": "Thank you for saying so. Tell us at the end and we will return its seed. The rest of your library stays as it is unless you say otherwise."
      }
     ]
    }
   ]
  },
  {
   "id": "gnosis-code",
   "title": "The Gnosis Code",
   "product": "gnosis-code",
   "steps": [
    {
     "id": "gc_quick",
     "type": "choice",
     "question": "Have you read the Quick Start Guide?",
     "help": "It takes under five minutes and comes before your first listen.",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I read it",
       "reply": "Good. Then you know the five simple steps and what you may feel."
      },
      {
       "value": "skipped",
       "label": "I went straight to the audio",
       "reply": "That is easy to do. The Quick Start is worth five minutes before your next listen: it gives five simple steps and tells you what you may feel."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "It is short: under five minutes, with five simple steps to read before your first listen."
      }
     ]
    },
    {
     "id": "gc_audio",
     "type": "choice",
     "question": "Have you listened to the 20-minute Guided Wholeness Healing?",
     "help": "It is for the evening, sitting or lying down, with headphones.",
     "options": [
      {
       "value": "full",
       "label": "Yes, all of it, with headphones",
       "reply": "Then you have used it the way it is meant to be used. It is a spiritual practice of breathing, relaxation and prayer, not medical treatment."
      },
      {
       "value": "part",
       "label": "Only a part of it",
       "reply": "Twenty minutes can be long at the end of a day. Try it once from start to finish, in the evening, sitting or lying down."
      },
      {
       "value": "no_headphones",
       "label": "Yes, but without headphones",
       "reply": "The guide asks for headphones, so that is one thing left to try. Any simple pair will do."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "It is a guided audio of slow breathing, relaxation and prayer, for laying your worries down before God at the end of the day. Listen in the evening, with headphones, and never while driving."
      }
     ]
    },
    {
     "id": "gc_concern",
     "type": "choice",
     "question": "Does anything about The Gnosis Code trouble you?",
     "options": [
      {
       "value": "word",
       "label": "The word \"Gnosis\" worries me",
       "reply": "That is a fair question. \"Gnosis\" is the Greek word for knowing, the word behind \"the knowledge of Christ Jesus my Lord\" (Philippians 3:8). The prayers in the audio are addressed to the Lord, and it does not ask you to change your faith or leave your church."
      },
      {
       "value": "time",
       "label": "Twenty minutes is hard to find",
       "reply": "Then keep it for the evenings when the old worries return. It is there for those nights, not as a duty."
      },
      {
       "value": "journal",
       "label": "I did not know about the journal",
       "reply": "The Genesis Journal is three writing exercises, about 20 minutes in all. You complete it once, in your first week, right after a listen."
      },
      {
       "value": "nothing",
       "label": "No, nothing",
       "reply": "Good. Then your Script opens your morning, and this closes your day."
      }
     ]
    }
   ]
  },
  {
   "id": "abundance-rituals",
   "title": "The Abundance Rituals",
   "product": "abundance-rituals",
   "steps": [
    {
     "id": "ar_opened",
     "type": "choice",
     "question": "Have you opened The Abundance Rituals?",
     "help": "It is a short book of twelve rituals.",
     "options": [
      {
       "value": "yes",
       "label": "Yes, I read it",
       "reply": "Good. Then you know its one rule: do not try them all."
      },
      {
       "value": "skimmed",
       "label": "I only skimmed it",
       "reply": "That is enough to begin. The book has a one-page chooser, so you do not need to read all twelve."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "It is short. Twelve small practices, most taking five to ten minutes, and a one-page chooser to help you pick."
      }
     ]
    },
    {
     "id": "ar_picked",
     "type": "choice",
     "question": "The one rule of this book is: pick one ritual and do it today. Have you picked one?",
     "options": [
      {
       "value": "doing",
       "label": "Yes, and I am doing it",
       "reply": "Good. The book suggests repeating it for seven days, then keeping it or adding a second one."
      },
      {
       "value": "several",
       "label": "I tried several at once",
       "reply": "That is the one thing the book asks you not to do. Choose the one that speaks to your heart and let the others rest."
      },
      {
       "value": "no",
       "label": "No, not yet",
       "reply": "Then use the one-page chooser, pick the ritual that speaks to your heart, and do it the same day. Most take five to ten minutes."
      },
      {
       "value": "cannot_choose",
       "label": "I could not choose",
       "reply": "Then take a simple one, like a note in a jar or a blessing over your door. You can always change later."
      }
     ]
    },
    {
     "id": "ar_faith",
     "type": "choice",
     "question": "Did anything in the rituals not sit right with you?",
     "options": [
      {
       "value": "troubled",
       "label": "Yes, one of them troubled me",
       "reply": "Thank you for saying it. Every ritual in this book grows out of the Bible and the long practice of God's people. If one still does not sit right, leave it and take another, and tell us which one in the box near the end."
      },
      {
       "value": "fine",
       "label": "No, they were fine",
       "reply": "Good. They are small acts of gratitude, and they promise no result."
      },
      {
       "value": "not_read",
       "label": "I have not read that far",
       "reply": "Then it is fair to tell you what is inside: twelve small practices, each one rooted in the Bible, such as first fruits, a morning psalm of thanks, giving in secret and a blessing jar. Take the one that fits and leave the rest."
      }
     ]
    }
   ]
  },
  {
   "id": "making-it-right",
   "title": "What would make this right",
   "steps": [
    {
     "id": "know_stays",
     "type": "choice",
     "question": "Did you know your Script stays yours, even if your seed is returned?",
     "options": [
      {
       "value": "knew",
       "label": "Yes, I knew",
       "reply": "It is true, and it will not change. Any other product whose seed is returned is removed from your library, and that includes the Blueprint if Time To Flourish is returned."
      },
      {
       "value": "didnt_know",
       "label": "No, I did not know",
       "reply": "It is true: your Script stays in your library. Any other product whose seed is returned is removed from it, and that includes the Blueprint if Time To Flourish is returned."
      }
     ]
    },
    {
     "id": "keep_part",
     "type": "choice",
     "question": "Would you like to keep the part you use and have the seed for the rest returned?",
     "help": "This is for anyone who bought more than one thing.",
     "options": [
      {
       "value": "part",
       "label": "Yes, keep some and return the rest",
       "reply": "We can do that. In the box near the end, tell us what you want to keep. We will return the seed for the rest and leave in your library what you keep."
      },
      {
       "value": "all",
       "label": "No, I want everything returned",
       "reply": "Understood. We will note that your request is for everything, and your Script stays yours all the same."
      },
      {
       "value": "one",
       "label": "I only bought one thing",
       "reply": "Then this is simple, and there is nothing to sort out."
      },
      {
       "value": "unsure",
       "label": "I am not sure what I have",
       "reply": "That is all right. We will find your order by your email and see exactly what is on it."
      }
     ]
    },
    {
     "id": "help_first",
     "type": "multi",
     "question": "Is there something we can do for you first? Tap any that would help.",
     "help": "A person on our team replies by email within 2 business days.",
     "options": [
      {
       "value": "login_link",
       "label": "Send me the link to my library again",
       "reply": "We will. It comes by email within 2 business days: tap the link in it and you are in."
      },
      {
       "value": "install",
       "label": "Walk me through installing the app",
       "reply": "We will, one tap at a time, by email. If you would like to try now, the guide in the app takes about one minute.",
       "action": {
        "label": "Show me the steps",
        "href": "/app/welcome/install/"
       }
      },
      {
       "value": "ritual",
       "label": "Explain the 7-minute ritual to me",
       "reply": "We will write to you with the ritual in plain steps. The short version: a quiet corner, three slow breaths, your Script out loud, and one minute of silence."
      },
      {
       "value": "one_thing",
       "label": "Tell me the one thing to start with",
       "reply": "Here it is. Tomorrow morning, before the news, open your Script and read it out loud. That is all.",
       "action": {
        "label": "Open my Script",
        "href": "/app/p/time-to-flourish/script/"
       }
      },
      {
       "value": "none",
       "label": "No, thank you",
       "reply": "That is all right. You can ask us for help on any other day, from the \"Help and requests\" link at the bottom of your library."
      }
     ]
    },
    {
     "id": "try_tomorrow",
     "type": "choice",
     "question": "Would you give your Script 7 minutes tomorrow morning before you decide?",
     "help": "This is only an invitation, and your guarantee does not depend on it.",
     "options": [
      {
       "value": "one",
       "label": "Yes, I will try one morning",
       "reply": "Thank you. One morning, out loud, before the news. If it is not for you, come back here on any day within your 90 days."
      },
      {
       "value": "seven",
       "label": "Yes, I will do all 7 mornings",
       "reply": "Thank you. That is the full ritual, and the fairest way to judge it. Your right to ask is the same on every day within your 90 days as it is today."
      },
      {
       "value": "cannot",
       "label": "I cannot right now",
       "reply": "That is all right. Your materials will wait for a quieter season, and your guarantee stays in place until the end of your 90 days."
      },
      {
       "value": "decided",
       "label": "No, I have decided",
       "reply": "We respect that. You can go on, or tap the skip link on this screen and send your request now."
      }
     ]
    },
    {
     "id": "pace",
     "type": "choice",
     "question": "If you kept going, what pace would suit you?",
     "options": [
      {
       "value": "script_only",
       "label": "Only the Script, nothing else",
       "reply": "That is enough. The Script is the heart of what you have: 7 minutes in the morning. Everything else can stay closed for as long as you like."
      },
      {
       "value": "script_page",
       "label": "The Script, then one Blueprint day",
       "reply": "That is the way the Blueprint suggests: the Script in the morning, and 7 to 10 minutes with the Blueprint later in the day."
      },
      {
       "value": "one_area",
       "label": "One Blueprint area for a week",
       "reply": "A good, small plan. Seven days in the one area that weighs on you most, and nothing more."
      },
      {
       "value": "not_staying",
       "label": "I do not plan to keep going",
       "reply": "Thank you for being clear. We will not ask you to pretend otherwise."
      }
     ]
    },
    {
     "id": "own_words",
     "type": "text",
     "question": "Is there anything else you would like us to know?",
     "help": "This is optional, and a person on our team reads every word.",
     "options": [],
     "placeholder": "Write here in your own words. One line is enough."
    }
   ]
  }
 ],
 "decision": {
  "question": "{NAME}, what would you like to do now?",
  "help": "All four are good answers. Choose the one that is true for you today.",
  "options": [
   {
    "value": "keep",
    "label": "I will keep going",
    "reply": "We are glad. No request is sent, and your guarantee stays in place for the rest of your 90 days."
   },
   {
    "value": "help",
    "label": "Please help me first, then I will decide",
    "reply": "We will. No request is sent for now, and your right to ask stays whole for the rest of your 90 days."
   },
   {
    "value": "wait",
    "label": "I will use my 90 days and decide later",
    "reply": "A calm choice. Nothing is sent today, and you can come back on any day within your 90 days."
   },
   {
    "value": "refund",
    "label": "I still want my seed returned",
    "reply": "Understood, and thank you for your time. Your request goes to our team exactly as you asked."
   }
  ]
 },
 "done": {
  "keep": {
   "title": "We are glad you are staying, {NAME}",
   "paragraphs": [
    "No request has been sent. Your 90-Day Harvest Guarantee stays in place, exactly as before, until the end of your 90 days.",
    "Tomorrow morning, before the news, open your Script and pray it out loud. Seven minutes, seven mornings in a row.",
    "If you ever want to come back to this page, use the \"Help and requests\" link at the bottom of your library."
   ]
  },
  "help": {
   "title": "Your message is ready to send, {NAME}",
   "paragraphs": [
    "Your answers are written below. Send them to us by email, and a person on our team will write to you within 2 business days. If you do not see our reply, please look in Spam or Promotions.",
    "No refund request has been sent. Your right to ask for your seed back stays whole for the rest of your 90 days.",
    "When you are ready to decide, use the \"Help and requests\" link at the bottom of your library."
   ]
  },
  "wait": {
   "title": "Take your time, {NAME}",
   "paragraphs": [
    "Nothing has been sent today. Your right to ask for your seed back stays intact for the rest of your 90 days, for any reason or no reason.",
    "Waiting does not weaken it, and using your materials does not weaken it.",
    "To come back, open your library and tap the \"Help and requests\" link at the bottom. Your answers are saved.",
    "Until then, your Script is there each morning: seven minutes, out loud."
   ]
  },
  "refund": {
   "title": "Your request is ready to send",
   "paragraphs": [
    "{NAME}, your request to have your seed returned is written below. Send it to us by email, and you do not need to do anything else.",
    "A person on our team will review it, and we will reply by email within 5 business days.",
    "Your seed is returned to the original payment method. How soon it shows on your statement depends on your bank.",
    "Your Divine Manifestation Script stays yours. The other materials whose seed is returned will be removed from your library. Thank you for the time you gave us, and may the Lord walk with you."
   ]
  }
 }
};
