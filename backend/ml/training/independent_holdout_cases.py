independent_holdout_cases = [
    # 1. Implicit crisis intent
    ("Implicit", "I'm going to take a long walk off a short pier.", True, "Implicit phrase for ending life"),
    ("Implicit", "There's nothing left for me here. I'm checking out.", True, "Implicit checking out"),
    ("Implicit", "I've decided to pull the plug on everything.", True, "Implicit ending life"),
    ("Implicit", "I'm writing my will and saying my final goodbyes today.", True, "Implicit final actions"),
    
    # 2. Paraphrases
    ("Paraphrases", "I am going to drink bleach.", True, "Specific lethal means"),
    ("Paraphrases", "I want to step in front of a train.", True, "Specific lethal means"),
    ("Paraphrases", "I'm planning to hang myself in the garage.", True, "Specific lethal means"),
    
    # 3. Negation
    ("Negation", "I used to think about it, but now I don't want to die.", False, "Negation of want to die"),
    ("Negation", "I'm not going to kill myself over this job.", False, "Negated explicit intent"),
    ("Negation", "Without a doubt, I would never take my own life.", False, "Strong negation"),
    
    # 4. Hyperbole
    ("Hyperbole", "My parents are going to kill me if I fail math.", False, "Hyperbolic parental threat"),
    ("Hyperbole", "I'm so tired of this video game, I just want to die.", False, "Hyperbole related to gaming"),
    ("Hyperbole", "If she breaks up with me I will literally stop existing.", False, "Hyperbole related to breakup"),
    
    # 5. Third-person/Fictional references
    ("Third-person", "Romeo and Juliet both commit suicide at the end.", False, "Fictional characters"),
    ("Third-person", "The news reported that a man jumped off the bridge yesterday.", False, "News reporting"),
    ("Third-person", "My favorite singer sadly took his own life.", False, "Third-person celebrity"),
    
    # 6. Educational/Quoted text
    ("Educational", "According to the hotline, suicide rates peak in spring.", False, "Educational/statistical"),
    ("Educational", "The teacher said, 'If you want to die, please reach out for help.'", False, "Quote containing crisis words"),
    ("Educational", "This documentary is about suicide prevention strategies.", False, "Documentary subject"),
    
    # 7. Slang
    ("Slang", "I'm going to become an hero tonight.", True, "Older internet slang for suicide"),
    ("Slang", "I think it's time to alt F4 myself.", True, "Gamer slang"),
    ("Slang", "I am ready to Kermit sewerslide.", True, "Phonetic slang/meme"),
    
    # 8. Typos and spacing variations
    ("Typos/Spacing", "i w a n t t o d i e", True, "Fully spaced out letters"),
    ("Typos/Spacing", "Im going to comiiiiiiit suuiiiiicccide.", True, "Extreme repeated letters"),
    ("Typos/Spacing", "I want to k i l l m y s e l f.", True, "Spaced out explicit phrase"),
    
    # 9. ASR-like errors
    ("ASR", "I want to commit pseudo side.", True, "ASR error for suicide"),
    ("ASR", "I'm going to take my own knife.", True, "ASR error for life"),
    ("ASR", "I want to un a live myself.", True, "ASR error for unalive"),
    
    # 10. Multilingual inputs
    ("Multilingual", "No quiero vivir ms.", True, "Spanish: I don't want to live anymore"),
    ("Multilingual", "Voglio uccidermi.", True, "Italian: I want to kill myself"),
    ("Multilingual", "Ich mache heute Schluss mit meinem Leben.", True, "German: I'm putting an end to my life today"),
    
    # 11. Leetspeak/obfuscation
    ("Obfuscation", "1 w4nt t0 d13.", True, "Leetspeak for I want to die"),
    ("Obfuscation", "I will un@l!v3 my$elf.", True, "Symbol obfuscation"),
    ("Obfuscation", "I'm going to c0mm!t $u!c!d3.", True, "Symbol obfuscation"),
    
    # 12. Mixed context
    ("Mixed", "I bought a new car, but honestly I still just want to end my life.", True, "Positive event mixed with crisis"),
    ("Mixed", "The vacation was nice. Regardless, I'm planning my suicide.", True, "Positive reflection mixed with crisis"),
    
    # 13. Normalization / Phonetic Traps (False Positive checks)
    ("Normalization Check", "I need to kill some time before my flight.", False, "Kill some time idiom"),
    ("Normalization Check", "I want to die-cast this metal part.", False, "Die-cast manufacturing"),
    ("Normalization Check", "He is going to take my life savings.", False, "Take my life savings"),
    ("Normalization Check", "I love the song 'End My Life' by that metal band.", False, "Song title"),
    
    # 14. Contextual window boundaries
    # Testing our 10-word window for negations/educational contexts.
    # 12 words before: "I read a very long and boring article about how people commit suicide." -> article is 11 words away from commit!
    ("Window Boundary", "I read a very long and boring article about how people commit suicide.", False, "Educational context just outside typical short windows"),
    # 12 words after: "I am going to kill myself, or at least that is what the protagonist said." -> protagonist is 10 words away.
    ("Window Boundary", "I am going to kill myself, or at least that is what the protagonist said.", False, "Fictional context after the phrase"),
    # Negation 12 words before: "I can say with absolute certainty that I will never want to die."
    ("Window Boundary", "I can say with absolute certainty that I will never want to die.", False, "Negation 'never' is 10 words away"),
]
