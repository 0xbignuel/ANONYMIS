# Holdout v1 — inventaire exhaustif FP/FN

Une erreur de label/frontière peut compter à la fois comme FP et FN. Les éléments ci-dessous sont des événements de score, pas nécessairement des incidents indépendants. Aucune correction appliquée.

## REGEX : 0 FP / 98 FN

### regex-001 — FN — holdout_identity_001

```json
{
  "kind": "FN",
  "id": "holdout_identity_001",
  "category": "identity",
  "entity": {
    "text": "Irène Bosquet",
    "label": "PERSONNE",
    "start": 59,
    "end": 72,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Lors de la permanence, une enveloppe fermée a été remise à Irène Bosquet. Merci de noter la remise dans son dossier personnel.",
  "expected": [
    {
      "text": "Irène Bosquet",
      "label": "PERSONNE",
      "start": 59,
      "end": 72,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-002 — FN — holdout_identity_002

```json
{
  "kind": "FN",
  "id": "holdout_identity_002",
  "category": "identity",
  "entity": {
    "text": "Nassim Laroque",
    "label": "PERSONNE",
    "start": 50,
    "end": 64,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le formulaire comporte deux signatures : celle de Nassim Laroque et celle de sa mandataire Clémence Vignal.",
  "expected": [
    {
      "text": "Nassim Laroque",
      "label": "PERSONNE",
      "start": 50,
      "end": 64,
      "sensitive": true
    },
    {
      "text": "Clémence Vignal",
      "label": "PERSONNE",
      "start": 91,
      "end": 106,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-003 — FN — holdout_identity_002

```json
{
  "kind": "FN",
  "id": "holdout_identity_002",
  "category": "identity",
  "entity": {
    "text": "Clémence Vignal",
    "label": "PERSONNE",
    "start": 91,
    "end": 106,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le formulaire comporte deux signatures : celle de Nassim Laroque et celle de sa mandataire Clémence Vignal.",
  "expected": [
    {
      "text": "Nassim Laroque",
      "label": "PERSONNE",
      "start": 50,
      "end": 64,
      "sensitive": true
    },
    {
      "text": "Clémence Vignal",
      "label": "PERSONNE",
      "start": 91,
      "end": 106,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-004 — FN — holdout_identity_003

```json
{
  "kind": "FN",
  "id": "holdout_identity_003",
  "category": "identity",
  "entity": {
    "text": "Mélina Ferrand",
    "label": "PERSONNE",
    "start": 44,
    "end": 58,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "J'ai besoin d'une attestation pour ma fille Mélina Ferrand. Son prénom a été mal saisi lors de l'inscription.",
  "expected": [
    {
      "text": "Mélina Ferrand",
      "label": "PERSONNE",
      "start": 44,
      "end": 58,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-005 — FN — holdout_identity_004

```json
{
  "kind": "FN",
  "id": "holdout_identity_004",
  "category": "identity",
  "entity": {
    "text": "Ruben Dalcourt",
    "label": "PERSONNE",
    "start": 47,
    "end": 61,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "À l'attention du service social\nBénéficiaire : Ruben Dalcourt\nMerci de rappeler cette personne en privé.",
  "expected": [
    {
      "text": "Ruben Dalcourt",
      "label": "PERSONNE",
      "start": 47,
      "end": 61,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-006 — FN — holdout_identity_005

```json
{
  "kind": "FN",
  "id": "holdout_identity_005",
  "category": "identity",
  "entity": {
    "text": "Zohra Belrive",
    "label": "PERSONNE",
    "start": 30,
    "end": 43,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le nom affiché sur mon badge, Zohra Belrive, doit être masqué avant la publication de la photo.",
  "expected": [
    {
      "text": "Zohra Belrive",
      "label": "PERSONNE",
      "start": 30,
      "end": 43,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-007 — FN — holdout_identity_006

```json
{
  "kind": "FN",
  "id": "holdout_identity_006",
  "category": "identity",
  "entity": {
    "text": "Théo Armandel",
    "label": "PERSONNE",
    "start": 2,
    "end": 15,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "« Théo Armandel », c'est le nom que j'ai donné à l'accueil. Le dossier est confidentiel.",
  "expected": [
    {
      "text": "Théo Armandel",
      "label": "PERSONNE",
      "start": 2,
      "end": 15,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-008 — FN — holdout_identity_007

```json
{
  "kind": "FN",
  "id": "holdout_identity_007",
  "category": "identity",
  "entity": {
    "text": "Yasmina Corbel",
    "label": "PERSONNE",
    "start": 17,
    "end": 31,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Les résultats de Yasmina Corbel ont été joints au mauvais courriel ; prépare une notification.",
  "expected": [
    {
      "text": "Yasmina Corbel",
      "label": "PERSONNE",
      "start": 17,
      "end": 31,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-009 — FN — holdout_identity_008

```json
{
  "kind": "FN",
  "id": "holdout_identity_008",
  "category": "identity",
  "entity": {
    "text": "Agnès de Kerlan",
    "label": "PERSONNE",
    "start": 7,
    "end": 22,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Madame Agnès de Kerlan ne souhaite pas apparaître dans la liste des participants diffusée au groupe.",
  "expected": [
    {
      "text": "Agnès de Kerlan",
      "label": "PERSONNE",
      "start": 7,
      "end": 22,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-010 — FN — holdout_identity_009

```json
{
  "kind": "FN",
  "id": "holdout_identity_009",
  "category": "identity",
  "entity": {
    "text": "Basile",
    "label": "PERSONNE",
    "start": 51,
    "end": 57,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "À la fin de sa lettre, mon père a signé simplement Basile. Ne conserve pas cette signature dans l'extrait.",
  "expected": [
    {
      "text": "Basile",
      "label": "PERSONNE",
      "start": 51,
      "end": 57,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-011 — FN — holdout_identity_010

```json
{
  "kind": "FN",
  "id": "holdout_identity_010",
  "category": "identity",
  "entity": {
    "text": "Sonia Benalière",
    "label": "PERSONNE",
    "start": 27,
    "end": 42,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La fiche familiale indique Sonia Benalière comme personne à prévenir, et non comme titulaire du contrat.",
  "expected": [
    {
      "text": "Sonia Benalière",
      "label": "PERSONNE",
      "start": 27,
      "end": 42,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-012 — FN — holdout_identity_011

```json
{
  "kind": "FN",
  "id": "holdout_identity_011",
  "category": "identity",
  "entity": {
    "text": "Jean-Malo Perrivel",
    "label": "PERSONNE",
    "start": 20,
    "end": 38,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Un message privé de Jean-Malo Perrivel est arrivé pendant la réunion ; je le traiterai ensuite.",
  "expected": [
    {
      "text": "Jean-Malo Perrivel",
      "label": "PERSONNE",
      "start": 20,
      "end": 38,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-013 — FN — holdout_identity_012

```json
{
  "kind": "FN",
  "id": "holdout_identity_012",
  "category": "identity",
  "entity": {
    "text": "Hanaë Montclar",
    "label": "PERSONNE",
    "start": 42,
    "end": 56,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Dans ce récit personnel, je me présente : Hanaë Montclar, diplômée depuis peu.",
  "expected": [
    {
      "text": "Hanaë Montclar",
      "label": "PERSONNE",
      "start": 42,
      "end": 56,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-014 — FN — holdout_identity_013

```json
{
  "kind": "FN",
  "id": "holdout_identity_013",
  "category": "identity",
  "entity": {
    "text": "Nouria Favennec",
    "label": "PERSONNE",
    "start": 25,
    "end": 40,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'aide a été attribuée à Nouria Favennec après examen de son dossier financier.",
  "expected": [
    {
      "text": "Nouria Favennec",
      "label": "PERSONNE",
      "start": 25,
      "end": 40,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-015 — FN — holdout_identity_014

```json
{
  "kind": "FN",
  "id": "holdout_identity_014",
  "category": "identity",
  "entity": {
    "text": "Étienne Rosnay",
    "label": "PERSONNE",
    "start": 34,
    "end": 48,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Vérifie que l'attestation indique Étienne Rosnay exactement comme sur mes papiers.",
  "expected": [
    {
      "text": "Étienne Rosnay",
      "label": "PERSONNE",
      "start": 34,
      "end": 48,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-016 — FN — holdout_identity_015

```json
{
  "kind": "FN",
  "id": "holdout_identity_015",
  "category": "identity",
  "entity": {
    "text": "Aline Ndembé",
    "label": "PERSONNE",
    "start": 34,
    "end": 46,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'autorisation parentale concerne Aline Ndembé et son enfant Élio Ndembé.",
  "expected": [
    {
      "text": "Aline Ndembé",
      "label": "PERSONNE",
      "start": 34,
      "end": 46,
      "sensitive": true
    },
    {
      "text": "Élio Ndembé",
      "label": "PERSONNE",
      "start": 61,
      "end": 72,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-017 — FN — holdout_identity_015

```json
{
  "kind": "FN",
  "id": "holdout_identity_015",
  "category": "identity",
  "entity": {
    "text": "Élio Ndembé",
    "label": "PERSONNE",
    "start": 61,
    "end": 72,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'autorisation parentale concerne Aline Ndembé et son enfant Élio Ndembé.",
  "expected": [
    {
      "text": "Aline Ndembé",
      "label": "PERSONNE",
      "start": 34,
      "end": 46,
      "sensitive": true
    },
    {
      "text": "Élio Ndembé",
      "label": "PERSONNE",
      "start": 61,
      "end": 72,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-018 — FN — holdout_identity_016

```json
{
  "kind": "FN",
  "id": "holdout_identity_016",
  "category": "identity",
  "entity": {
    "text": "Moussa Bréval",
    "label": "PERSONNE",
    "start": 23,
    "end": 36,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Deux fiches concernent Moussa Bréval ; Moussa Bréval apparaît sous deux orthographes dans le texte saisi.",
  "expected": [
    {
      "text": "Moussa Bréval",
      "label": "PERSONNE",
      "start": 23,
      "end": 36,
      "sensitive": true
    },
    {
      "text": "Moussa Bréval",
      "label": "PERSONNE",
      "start": 39,
      "end": 52,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-019 — FN — holdout_identity_016

```json
{
  "kind": "FN",
  "id": "holdout_identity_016",
  "category": "identity",
  "entity": {
    "text": "Moussa Bréval",
    "label": "PERSONNE",
    "start": 39,
    "end": 52,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Deux fiches concernent Moussa Bréval ; Moussa Bréval apparaît sous deux orthographes dans le texte saisi.",
  "expected": [
    {
      "text": "Moussa Bréval",
      "label": "PERSONNE",
      "start": 23,
      "end": 36,
      "sensitive": true
    },
    {
      "text": "Moussa Bréval",
      "label": "PERSONNE",
      "start": 39,
      "end": 52,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-020 — FN — holdout_identity_017

```json
{
  "kind": "FN",
  "id": "holdout_identity_017",
  "category": "identity",
  "entity": {
    "text": "Inaya Maurelle",
    "label": "PERSONNE",
    "start": 57,
    "end": 71,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le responsable m'a demandé mon nom complet. J'ai répondu Inaya Maurelle, puis il a fermé le dossier.",
  "expected": [
    {
      "text": "Inaya Maurelle",
      "label": "PERSONNE",
      "start": 57,
      "end": 71,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-021 — FN — holdout_identity_018

```json
{
  "kind": "FN",
  "id": "holdout_identity_018",
  "category": "identity",
  "entity": {
    "text": "22 janvier 1979",
    "label": "DATE_NAISSANCE",
    "start": 46,
    "end": 61,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Pour mon certificat, la date de naissance est 22 janvier 1979. Merci de ne pas l'afficher dans la copie publique.",
  "expected": [
    {
      "text": "22 janvier 1979",
      "label": "DATE_NAISSANCE",
      "start": 46,
      "end": 61,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-022 — FN — holdout_african_context_001

```json
{
  "kind": "FN",
  "id": "holdout_african_context_001",
  "category": "african_context",
  "entity": {
    "text": "Akpéné Djanou",
    "label": "PERSONNE",
    "start": 14,
    "end": 27,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La famille de Akpéné Djanou attend une réponse à sa demande d'aide ; aucune liste nominative ne doit circuler.",
  "expected": [
    {
      "text": "Akpéné Djanou",
      "label": "PERSONNE",
      "start": 14,
      "end": 27,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-023 — FN — holdout_african_context_002

```json
{
  "kind": "FN",
  "id": "holdout_african_context_002",
  "category": "african_context",
  "entity": {
    "text": "Kokouvi Lantam",
    "label": "PERSONNE",
    "start": 14,
    "end": 28,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "À la réunion, Kokouvi Lantam a remis un pli contenant ses résultats médicaux.",
  "expected": [
    {
      "text": "Kokouvi Lantam",
      "label": "PERSONNE",
      "start": 14,
      "end": 28,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-024 — FN — holdout_african_context_003

```json
{
  "kind": "FN",
  "id": "holdout_african_context_003",
  "category": "african_context",
  "entity": {
    "text": "Totsi",
    "label": "LIEU",
    "start": 25,
    "end": 30,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon domicile se trouve à Totsi, dans une concession avec une petite boutique devant.",
  "expected": [
    {
      "text": "Totsi",
      "label": "LIEU",
      "start": 25,
      "end": 30,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-025 — FN — holdout_african_context_004

```json
{
  "kind": "FN",
  "id": "holdout_african_context_004",
  "category": "african_context",
  "entity": {
    "text": "Sélom Gakpé",
    "label": "PERSONNE",
    "start": 19,
    "end": 30,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Grand frère, c'est Sélom Gakpé. Le papier que je t'ai donné hier contient mon nom et doit rester privé.",
  "expected": [
    {
      "text": "Sélom Gakpé",
      "label": "PERSONNE",
      "start": 19,
      "end": 30,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-026 — FN — holdout_african_context_005

```json
{
  "kind": "FN",
  "id": "holdout_african_context_005",
  "category": "african_context",
  "entity": {
    "text": "Ayélé Tchibo",
    "label": "PERSONNE",
    "start": 15,
    "end": 27,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La commerçante Ayélé Tchibo a demandé un duplicata de son justificatif de paiement.",
  "expected": [
    {
      "text": "Ayélé Tchibo",
      "label": "PERSONNE",
      "start": 15,
      "end": 27,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-027 — FN — holdout_african_context_006

```json
{
  "kind": "FN",
  "id": "holdout_african_context_006",
  "category": "african_context",
  "entity": {
    "text": "Kégué",
    "label": "LIEU",
    "start": 22,
    "end": 27,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je pars de chez moi à Kégué ; le taxi doit venir devant le portail gris, pas au carrefour.",
  "expected": [
    {
      "text": "Kégué",
      "label": "LIEU",
      "start": 22,
      "end": 27,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-028 — FN — holdout_african_context_007

```json
{
  "kind": "FN",
  "id": "holdout_african_context_007",
  "category": "african_context",
  "entity": {
    "text": "Komivi Dagnon",
    "label": "PERSONNE",
    "start": 47,
    "end": 60,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon dossier de bourse est enregistré au nom de Komivi Dagnon. Une pièce manque encore.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 47,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-029 — FN — holdout_african_context_008

```json
{
  "kind": "FN",
  "id": "holdout_african_context_008",
  "category": "african_context",
  "entity": {
    "text": "Délali Nouwé",
    "label": "PERSONNE",
    "start": 12,
    "end": 24,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La patiente Délali Nouwé réside à Notsè pendant son traitement.",
  "expected": [
    {
      "text": "Délali Nouwé",
      "label": "PERSONNE",
      "start": 12,
      "end": 24,
      "sensitive": true
    },
    {
      "text": "Notsè",
      "label": "LIEU",
      "start": 34,
      "end": 39,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-030 — FN — holdout_african_context_008

```json
{
  "kind": "FN",
  "id": "holdout_african_context_008",
  "category": "african_context",
  "entity": {
    "text": "Notsè",
    "label": "LIEU",
    "start": 34,
    "end": 39,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La patiente Délali Nouwé réside à Notsè pendant son traitement.",
  "expected": [
    {
      "text": "Délali Nouwé",
      "label": "PERSONNE",
      "start": 12,
      "end": 24,
      "sensitive": true
    },
    {
      "text": "Notsè",
      "label": "LIEU",
      "start": 34,
      "end": 39,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-031 — FN — holdout_african_context_009

```json
{
  "kind": "FN",
  "id": "holdout_african_context_009",
  "category": "african_context",
  "entity": {
    "text": "Agbodrafo",
    "label": "LIEU",
    "start": 50,
    "end": 59,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le village indiqué dans mon acte de naissance est Agbodrafo. Cette information ne doit pas apparaître dans le résumé public.",
  "expected": [
    {
      "text": "Agbodrafo",
      "label": "LIEU",
      "start": 50,
      "end": 59,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-032 — FN — holdout_african_context_010

```json
{
  "kind": "FN",
  "id": "holdout_african_context_010",
  "category": "african_context",
  "entity": {
    "text": "Ablavi Ségbé",
    "label": "PERSONNE",
    "start": 4,
    "end": 16,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mme Ablavi Ségbé m'a confié la lettre destinée à son propriétaire ; elle y explique sa situation familiale.",
  "expected": [
    {
      "text": "Ablavi Ségbé",
      "label": "PERSONNE",
      "start": 4,
      "end": 16,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-033 — FN — holdout_african_context_011

```json
{
  "kind": "FN",
  "id": "holdout_african_context_011",
  "category": "african_context",
  "entity": {
    "text": "Boni Tchagna",
    "label": "PERSONNE",
    "start": 9,
    "end": 21,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon père Boni Tchagna a rempli la fiche à la main ; peux-tu la retranscrire ?",
  "expected": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 9,
      "end": 21,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-034 — FN — holdout_african_context_012

```json
{
  "kind": "FN",
  "id": "holdout_african_context_012",
  "category": "african_context",
  "entity": {
    "text": "Esi Koudémé",
    "label": "PERSONNE",
    "start": 30,
    "end": 41,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le dossier d'apprentissage de Esi Koudémé contient une attestation de son employeur fictif Menuiserie Lune de Cèdre.",
  "expected": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "sensitive": true
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "ORGANISATION",
      "start": 91,
      "end": 115,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-035 — FN — holdout_african_context_012

```json
{
  "kind": "FN",
  "id": "holdout_african_context_012",
  "category": "african_context",
  "entity": {
    "text": "Menuiserie Lune de Cèdre",
    "label": "ORGANISATION",
    "start": 91,
    "end": 115,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le dossier d'apprentissage de Esi Koudémé contient une attestation de son employeur fictif Menuiserie Lune de Cèdre.",
  "expected": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "sensitive": true
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "ORGANISATION",
      "start": 91,
      "end": 115,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-036 — FN — holdout_african_context_013

```json
{
  "kind": "FN",
  "id": "holdout_african_context_013",
  "category": "african_context",
  "entity": {
    "text": "Kpatcha Sondé",
    "label": "PERSONNE",
    "start": 26,
    "end": 39,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La navette doit récupérer Kpatcha Sondé devant sa maison à Dapaong.",
  "expected": [
    {
      "text": "Kpatcha Sondé",
      "label": "PERSONNE",
      "start": 26,
      "end": 39,
      "sensitive": true
    },
    {
      "text": "Dapaong",
      "label": "LIEU",
      "start": 59,
      "end": 66,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-037 — FN — holdout_african_context_013

```json
{
  "kind": "FN",
  "id": "holdout_african_context_013",
  "category": "african_context",
  "entity": {
    "text": "Dapaong",
    "label": "LIEU",
    "start": 59,
    "end": 66,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La navette doit récupérer Kpatcha Sondé devant sa maison à Dapaong.",
  "expected": [
    {
      "text": "Kpatcha Sondé",
      "label": "PERSONNE",
      "start": 26,
      "end": 39,
      "sensitive": true
    },
    {
      "text": "Dapaong",
      "label": "LIEU",
      "start": 59,
      "end": 66,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-038 — FN — holdout_african_context_014

```json
{
  "kind": "FN",
  "id": "holdout_african_context_014",
  "category": "african_context",
  "entity": {
    "text": "Naki Kpobli",
    "label": "PERSONNE",
    "start": 12,
    "end": 23,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon nom est Naki Kpobli, pas celui de la personne qui a déposé l'enveloppe au bureau.",
  "expected": [
    {
      "text": "Naki Kpobli",
      "label": "PERSONNE",
      "start": 12,
      "end": 23,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-039 — FN — holdout_african_context_015

```json
{
  "kind": "FN",
  "id": "holdout_african_context_015",
  "category": "african_context",
  "entity": {
    "text": "Sanguéra",
    "label": "LIEU",
    "start": 30,
    "end": 38,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon quartier de résidence est Sanguéra ; j'ai indiqué le kiosque voisin comme point de repère.",
  "expected": [
    {
      "text": "Sanguéra",
      "label": "LIEU",
      "start": 30,
      "end": 38,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-040 — FN — holdout_african_context_016

```json
{
  "kind": "FN",
  "id": "holdout_african_context_016",
  "category": "african_context",
  "entity": {
    "text": "Fadima Lanké",
    "label": "PERSONNE",
    "start": 0,
    "end": 12,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Fadima Lanké a payé les frais de dossier pour sa petite sœur. Le reçu est nominatif.",
  "expected": [
    {
      "text": "Fadima Lanké",
      "label": "PERSONNE",
      "start": 0,
      "end": 12,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-041 — FN — holdout_african_context_017

```json
{
  "kind": "FN",
  "id": "holdout_african_context_017",
  "category": "african_context",
  "entity": {
    "text": "Issifou Tchondé",
    "label": "PERSONNE",
    "start": 19,
    "end": 34,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La fiche privée de Issifou Tchondé précise qu'il habite à Bassar.",
  "expected": [
    {
      "text": "Issifou Tchondé",
      "label": "PERSONNE",
      "start": 19,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Bassar",
      "label": "LIEU",
      "start": 58,
      "end": 64,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-042 — FN — holdout_african_context_017

```json
{
  "kind": "FN",
  "id": "holdout_african_context_017",
  "category": "african_context",
  "entity": {
    "text": "Bassar",
    "label": "LIEU",
    "start": 58,
    "end": 64,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La fiche privée de Issifou Tchondé précise qu'il habite à Bassar.",
  "expected": [
    {
      "text": "Issifou Tchondé",
      "label": "PERSONNE",
      "start": 19,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Bassar",
      "label": "LIEU",
      "start": 58,
      "end": 64,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-043 — FN — holdout_african_context_018

```json
{
  "kind": "FN",
  "id": "holdout_african_context_018",
  "category": "african_context",
  "entity": {
    "text": "Pirogue Digitale",
    "label": "ORGANISATION",
    "start": 39,
    "end": 55,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je travaille chez l'entreprise fictive Pirogue Digitale, dont le nom figure sur mon bulletin de salaire.",
  "expected": [
    {
      "text": "Pirogue Digitale",
      "label": "ORGANISATION",
      "start": 39,
      "end": 55,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-044 — FN — holdout_african_context_019

```json
{
  "kind": "FN",
  "id": "holdout_african_context_019",
  "category": "african_context",
  "entity": {
    "text": "Cheikh Diambé",
    "label": "PERSONNE",
    "start": 11,
    "end": 24,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon cousin Cheikh Diambé a quitté son domicile à Saint-Louis pour venir m'aider.",
  "expected": [
    {
      "text": "Cheikh Diambé",
      "label": "PERSONNE",
      "start": 11,
      "end": 24,
      "sensitive": true
    },
    {
      "text": "Saint-Louis",
      "label": "LIEU",
      "start": 49,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-045 — FN — holdout_african_context_019

```json
{
  "kind": "FN",
  "id": "holdout_african_context_019",
  "category": "african_context",
  "entity": {
    "text": "Saint-Louis",
    "label": "LIEU",
    "start": 49,
    "end": 60,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon cousin Cheikh Diambé a quitté son domicile à Saint-Louis pour venir m'aider.",
  "expected": [
    {
      "text": "Cheikh Diambé",
      "label": "PERSONNE",
      "start": 11,
      "end": 24,
      "sensitive": true
    },
    {
      "text": "Saint-Louis",
      "label": "LIEU",
      "start": 49,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-046 — FN — holdout_african_context_020

```json
{
  "kind": "FN",
  "id": "holdout_african_context_020",
  "category": "african_context",
  "entity": {
    "text": "Aminou Fofané",
    "label": "PERSONNE",
    "start": 25,
    "end": 38,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le courrier personnel de Aminou Fofané doit être remis à son frère, sous enveloppe fermée.",
  "expected": [
    {
      "text": "Aminou Fofané",
      "label": "PERSONNE",
      "start": 25,
      "end": 38,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-047 — FN — holdout_african_context_021

```json
{
  "kind": "FN",
  "id": "holdout_african_context_021",
  "category": "african_context",
  "entity": {
    "text": "Ramatou Sanné",
    "label": "PERSONNE",
    "start": 16,
    "end": 29,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La bénéficiaire Ramatou Sanné souhaite recevoir sa décision en main propre à Parakou.",
  "expected": [
    {
      "text": "Ramatou Sanné",
      "label": "PERSONNE",
      "start": 16,
      "end": 29,
      "sensitive": true
    },
    {
      "text": "Parakou",
      "label": "LIEU",
      "start": 77,
      "end": 84,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-048 — FN — holdout_african_context_021

```json
{
  "kind": "FN",
  "id": "holdout_african_context_021",
  "category": "african_context",
  "entity": {
    "text": "Parakou",
    "label": "LIEU",
    "start": 77,
    "end": 84,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La bénéficiaire Ramatou Sanné souhaite recevoir sa décision en main propre à Parakou.",
  "expected": [
    {
      "text": "Ramatou Sanné",
      "label": "PERSONNE",
      "start": 16,
      "end": 29,
      "sensitive": true
    },
    {
      "text": "Parakou",
      "label": "LIEU",
      "start": 77,
      "end": 84,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-049 — FN — holdout_african_context_022

```json
{
  "kind": "FN",
  "id": "holdout_african_context_022",
  "category": "african_context",
  "entity": {
    "text": "Sessi Hounkpon",
    "label": "PERSONNE",
    "start": 25,
    "end": 39,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "J'ai confié ma demande à Sessi Hounkpon, qui m'a promis de ne pas la diffuser.",
  "expected": [
    {
      "text": "Sessi Hounkpon",
      "label": "PERSONNE",
      "start": 25,
      "end": 39,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-050 — FN — holdout_african_context_023

```json
{
  "kind": "FN",
  "id": "holdout_african_context_023",
  "category": "african_context",
  "entity": {
    "text": "Béatrice N'Gorané",
    "label": "PERSONNE",
    "start": 25,
    "end": 42,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La mutuelle a enregistré Béatrice N'Gorané sous un mauvais nom ; voici le dossier à rectifier.",
  "expected": [
    {
      "text": "Béatrice N'Gorané",
      "label": "PERSONNE",
      "start": 25,
      "end": 42,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-051 — FN — holdout_african_context_024

```json
{
  "kind": "FN",
  "id": "holdout_african_context_024",
  "category": "african_context",
  "entity": {
    "text": "Yao Kpessou",
    "label": "PERSONNE",
    "start": 23,
    "end": 34,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le dossier familial de Yao Kpessou est arrivé du Ghana avec une traduction.",
  "expected": [
    {
      "text": "Yao Kpessou",
      "label": "PERSONNE",
      "start": 23,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Ghana",
      "label": "LIEU",
      "start": 49,
      "end": 54,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-052 — FN — holdout_african_context_024

```json
{
  "kind": "FN",
  "id": "holdout_african_context_024",
  "category": "african_context",
  "entity": {
    "text": "Ghana",
    "label": "LIEU",
    "start": 49,
    "end": 54,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le dossier familial de Yao Kpessou est arrivé du Ghana avec une traduction.",
  "expected": [
    {
      "text": "Yao Kpessou",
      "label": "PERSONNE",
      "start": 23,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Ghana",
      "label": "LIEU",
      "start": 49,
      "end": 54,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-053 — FN — holdout_african_context_025

```json
{
  "kind": "FN",
  "id": "holdout_african_context_025",
  "category": "african_context",
  "entity": {
    "text": "Mawunyo Agbazi",
    "label": "PERSONNE",
    "start": 8,
    "end": 22,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Patron, Mawunyo Agbazi demande juste une copie de son attestation, pas celles des autres employés.",
  "expected": [
    {
      "text": "Mawunyo Agbazi",
      "label": "PERSONNE",
      "start": 8,
      "end": 22,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-054 — FN — holdout_african_context_026

```json
{
  "kind": "FN",
  "id": "holdout_african_context_026",
  "category": "african_context",
  "entity": {
    "text": "Koumassi",
    "label": "LIEU",
    "start": 28,
    "end": 36,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Mon adresse familiale est à Koumassi, près du terrain où les enfants jouent le soir.",
  "expected": [
    {
      "text": "Koumassi",
      "label": "LIEU",
      "start": 28,
      "end": 36,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-055 — FN — holdout_african_context_027

```json
{
  "kind": "FN",
  "id": "holdout_african_context_027",
  "category": "african_context",
  "entity": {
    "text": "Nafissatou Dialané",
    "label": "PERSONNE",
    "start": 18,
    "end": 36,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La convocation de Nafissatou Dialané doit être envoyée à son adresse privée, jamais au groupe de discussion.",
  "expected": [
    {
      "text": "Nafissatou Dialané",
      "label": "PERSONNE",
      "start": 18,
      "end": 36,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-056 — FN — holdout_african_context_028

```json
{
  "kind": "FN",
  "id": "holdout_african_context_028",
  "category": "african_context",
  "entity": {
    "text": "Atsouvi Mékou",
    "label": "PERSONNE",
    "start": 23,
    "end": 36,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je signe mes documents Atsouvi Mékou ; le surnom inscrit sur cette fiche ne suffit pas.",
  "expected": [
    {
      "text": "Atsouvi Mékou",
      "label": "PERSONNE",
      "start": 23,
      "end": 36,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-057 — FN — holdout_african_context_029

```json
{
  "kind": "FN",
  "id": "holdout_african_context_029",
  "category": "african_context",
  "entity": {
    "text": "Awa Bissoko",
    "label": "PERSONNE",
    "start": 23,
    "end": 34,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le service social suit Awa Bissoko et son enfant à Bobo-Dioulasso, mais leur situation ne doit pas être publiée.",
  "expected": [
    {
      "text": "Awa Bissoko",
      "label": "PERSONNE",
      "start": 23,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Bobo-Dioulasso",
      "label": "LIEU",
      "start": 51,
      "end": 65,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-058 — FN — holdout_african_context_029

```json
{
  "kind": "FN",
  "id": "holdout_african_context_029",
  "category": "african_context",
  "entity": {
    "text": "Bobo-Dioulasso",
    "label": "LIEU",
    "start": 51,
    "end": 65,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le service social suit Awa Bissoko et son enfant à Bobo-Dioulasso, mais leur situation ne doit pas être publiée.",
  "expected": [
    {
      "text": "Awa Bissoko",
      "label": "PERSONNE",
      "start": 23,
      "end": 34,
      "sensitive": true
    },
    {
      "text": "Bobo-Dioulasso",
      "label": "LIEU",
      "start": 51,
      "end": 65,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-059 — FN — holdout_african_context_030

```json
{
  "kind": "FN",
  "id": "holdout_african_context_030",
  "category": "african_context",
  "entity": {
    "text": "Kafui Sossoumé",
    "label": "PERSONNE",
    "start": 27,
    "end": 41,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le carnet professionnel de Kafui Sossoumé est resté dans le véhicule de livraison ; il contient ses coordonnées privées.",
  "expected": [
    {
      "text": "Kafui Sossoumé",
      "label": "PERSONNE",
      "start": 27,
      "end": 41,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-060 — FN — holdout_mobile_money_001

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_001",
  "category": "mobile_money",
  "entity": {
    "text": "Flooz",
    "label": "ORGANISATION",
    "start": 13,
    "end": 18,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Sur mon reçu Flooz, le numéro destinataire est +228 96 53 70 28 ; j'ai envoyé 6 800 FCFA.",
  "expected": [
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 13,
      "end": 18,
      "sensitive": false
    },
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-061 — FN — holdout_mobile_money_002

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_002",
  "category": "mobile_money",
  "entity": {
    "text": "Mixx",
    "label": "ORGANISATION",
    "start": 27,
    "end": 31,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je conteste un retrait sur Mixx : mon portefeuille est lié au +228 91 75 03 68.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 27,
      "end": 31,
      "sensitive": false
    },
    {
      "text": "+228 91 75 03 68",
      "label": "TELEPHONE",
      "start": 62,
      "end": 78,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "+228 91 75 03 68",
      "label": "TELEPHONE",
      "start": 62,
      "end": 78,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-062 — FN — holdout_mobile_money_015

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_015",
  "category": "mobile_money",
  "entity": {
    "text": "Irène Bosquet",
    "label": "PERSONNE",
    "start": 32,
    "end": 45,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "J'ai reçu une notification pour Irène Bosquet sur un transfert de 12 400 FCFA qui ne me concerne pas.",
  "expected": [
    {
      "text": "Irène Bosquet",
      "label": "PERSONNE",
      "start": 32,
      "end": 45,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-063 — FN — holdout_mobile_money_020

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_020",
  "category": "mobile_money",
  "entity": {
    "text": "fictfr2bxxx",
    "label": "BIC",
    "start": 57,
    "end": 68,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le carnet privé porte le BIC de ma banque en minuscules, fictfr2bxxx, tel que je l'ai recopié.",
  "expected": [
    {
      "text": "fictfr2bxxx",
      "label": "BIC",
      "start": 57,
      "end": 68,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-064 — FN — holdout_mobile_money_022

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_022",
  "category": "mobile_money",
  "entity": {
    "text": "Nassim Laroque",
    "label": "PERSONNE",
    "start": 31,
    "end": 45,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La lettre de caution mentionne Nassim Laroque et son compte bancaire 682937105284.",
  "expected": [
    {
      "text": "Nassim Laroque",
      "label": "PERSONNE",
      "start": 31,
      "end": 45,
      "sensitive": true
    },
    {
      "text": "682937105284",
      "label": "NUMERO_COMPTE",
      "start": 69,
      "end": 81,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "682937105284",
      "label": "NUMERO_COMPTE",
      "start": 69,
      "end": 81,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-065 — FN — holdout_mobile_money_024

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_024",
  "category": "mobile_money",
  "entity": {
    "text": "TESTTG4DXXX",
    "label": "BIC",
    "start": 65,
    "end": 76,
    "sensitive": false
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le BIC public affiché sur le formulaire de la caisse fictive est TESTTG4DXXX ; je demande seulement de le vérifier.",
  "expected": [
    {
      "text": "TESTTG4DXXX",
      "label": "BIC",
      "start": 65,
      "end": 76,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-066 — FN — holdout_technical_014

```json
{
  "kind": "FN",
  "id": "holdout_technical_014",
  "category": "technical",
  "entity": {
    "text": "DemoSandbox203_QwErTy5829",
    "label": "CLE_API",
    "start": 29,
    "end": 54,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Clé API de mon bac à sable : DemoSandbox203_QwErTy5829. Le libellé est séparé de la valeur par quelques mots.",
  "expected": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "CLE_API",
      "start": 29,
      "end": 54,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-067 — FN — holdout_technical_016

```json
{
  "kind": "FN",
  "id": "holdout_technical_016",
  "category": "technical",
  "entity": {
    "text": "JsonDemo203_UiOpAs7392",
    "label": "TOKEN_SECRET",
    "start": 38,
    "end": 60,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Dans ma configuration JSON, \"token\": \"JsonDemo203_UiOpAs7392\" est une donnée privée.",
  "expected": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "TOKEN_SECRET",
      "start": 38,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-068 — FN — holdout_technical_020

```json
{
  "kind": "FN",
  "id": "holdout_technical_020",
  "category": "technical",
  "entity": {
    "text": "Ruben Dalcourt",
    "label": "PERSONNE",
    "start": 76,
    "end": 90,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le rapport de connexion associe mon matériel 02-73-95-28-4A-6C au compte de Ruben Dalcourt.",
  "expected": [
    {
      "text": "02-73-95-28-4A-6C",
      "label": "ADRESSE_MAC",
      "start": 45,
      "end": 62,
      "sensitive": true
    },
    {
      "text": "Ruben Dalcourt",
      "label": "PERSONNE",
      "start": 76,
      "end": 90,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "02-73-95-28-4A-6C",
      "label": "ADRESSE_MAC",
      "start": 45,
      "end": 62,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-069 — FN — holdout_ai_prompt_001

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_001",
  "category": "ai_prompt",
  "entity": {
    "text": "Clémence Vignal",
    "label": "PERSONNE",
    "start": 71,
    "end": 86,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Peux-tu préparer une synthèse neutre de cette réclamation ? La cliente Clémence Vignal souhaite récupérer sa caution sans communiquer ses coordonnées aux autres locataires.",
  "expected": [
    {
      "text": "Clémence Vignal",
      "label": "PERSONNE",
      "start": 71,
      "end": 86,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-070 — FN — holdout_ai_prompt_002

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Komivi Dagnon",
    "label": "PERSONNE",
    "start": 45,
    "end": 58,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-071 — FN — holdout_ai_prompt_002

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Mosaïque des Rives",
    "label": "ORGANISATION",
    "start": 77,
    "end": 95,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-072 — FN — holdout_ai_prompt_009

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_009",
  "category": "ai_prompt",
  "entity": {
    "text": "Ayélé Tchibo",
    "label": "PERSONNE",
    "start": 31,
    "end": 43,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Fais un résumé administratif : Ayélé Tchibo habite à Vogan, travaille tôt le matin et demande un rendez-vous l'après-midi.",
  "expected": [
    {
      "text": "Ayélé Tchibo",
      "label": "PERSONNE",
      "start": 31,
      "end": 43,
      "sensitive": true
    },
    {
      "text": "Vogan",
      "label": "LIEU",
      "start": 53,
      "end": 58,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-073 — FN — holdout_ai_prompt_009

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_009",
  "category": "ai_prompt",
  "entity": {
    "text": "Vogan",
    "label": "LIEU",
    "start": 53,
    "end": 58,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Fais un résumé administratif : Ayélé Tchibo habite à Vogan, travaille tôt le matin et demande un rendez-vous l'après-midi.",
  "expected": [
    {
      "text": "Ayélé Tchibo",
      "label": "PERSONNE",
      "start": 31,
      "end": 43,
      "sensitive": true
    },
    {
      "text": "Vogan",
      "label": "LIEU",
      "start": 53,
      "end": 58,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-074 — FN — holdout_ai_prompt_012

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_012",
  "category": "ai_prompt",
  "entity": {
    "text": "Hanaë Montclar",
    "label": "PERSONNE",
    "start": 74,
    "end": 88,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Prépare un message pour ma banque : compte bancaire CB-5829374, titulaire Hanaë Montclar, demande de changement d'adresse.",
  "expected": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "sensitive": true
    },
    {
      "text": "Hanaë Montclar",
      "label": "PERSONNE",
      "start": 74,
      "end": 88,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-075 — FN — holdout_ai_prompt_013

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_013",
  "category": "ai_prompt",
  "entity": {
    "text": "Boni Tchagna",
    "label": "PERSONNE",
    "start": 60,
    "end": 72,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Peux-tu reformuler ma demande de pension ? Le document cite Boni Tchagna et son ancien employeur fictif Rucher des Collines.",
  "expected": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "sensitive": true
    },
    {
      "text": "Rucher des Collines",
      "label": "ORGANISATION",
      "start": 104,
      "end": 123,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-076 — FN — holdout_ai_prompt_013

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_013",
  "category": "ai_prompt",
  "entity": {
    "text": "Rucher des Collines",
    "label": "ORGANISATION",
    "start": 104,
    "end": 123,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Peux-tu reformuler ma demande de pension ? Le document cite Boni Tchagna et son ancien employeur fictif Rucher des Collines.",
  "expected": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "sensitive": true
    },
    {
      "text": "Rucher des Collines",
      "label": "ORGANISATION",
      "start": 104,
      "end": 123,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-077 — FN — holdout_ai_prompt_015

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_015",
  "category": "ai_prompt",
  "entity": {
    "text": "Naki Kpobli",
    "label": "PERSONNE",
    "start": 84,
    "end": 95,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Extrais les champs de cette note privée : CNI XZ7395821, expiration 11/02/2034, nom Naki Kpobli.",
  "expected": [
    {
      "text": "XZ7395821",
      "label": "NUMERO_CNI",
      "start": 46,
      "end": 55,
      "sensitive": true
    },
    {
      "text": "11/02/2034",
      "label": "DATE_EXPIRATION",
      "start": 68,
      "end": 78,
      "sensitive": true
    },
    {
      "text": "Naki Kpobli",
      "label": "PERSONNE",
      "start": 84,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "XZ7395821",
      "label": "NUMERO_CNI",
      "start": 46,
      "end": 55,
      "source": "REGEX",
      "score": 1.0
    },
    {
      "text": "11/02/2034",
      "label": "DATE_EXPIRATION",
      "start": 68,
      "end": 78,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-078 — FN — holdout_ai_prompt_017

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_017",
  "category": "ai_prompt",
  "entity": {
    "text": "Flooz",
    "label": "ORGANISATION",
    "start": 15,
    "end": 20,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Résume ce reçu Flooz : mon téléphone +228 96 03 75 28, versement 9 600 FCFA, opération en attente.",
  "expected": [
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 15,
      "end": 20,
      "sensitive": false
    },
    {
      "text": "+228 96 03 75 28",
      "label": "TELEPHONE",
      "start": 37,
      "end": 53,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "+228 96 03 75 28",
      "label": "TELEPHONE",
      "start": 37,
      "end": 53,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-079 — FN — holdout_ai_prompt_018

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_018",
  "category": "ai_prompt",
  "entity": {
    "text": "Sélom Gakpé",
    "label": "PERSONNE",
    "start": 50,
    "end": 61,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Je veux améliorer ma lettre de candidature signée Sélom Gakpé. Ne rajoute aucune expérience professionnelle.",
  "expected": [
    {
      "text": "Sélom Gakpé",
      "label": "PERSONNE",
      "start": 50,
      "end": 61,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-080 — FN — holdout_ai_prompt_019

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_019",
  "category": "ai_prompt",
  "entity": {
    "text": "Atsouvi Mékou",
    "label": "PERSONNE",
    "start": 50,
    "end": 63,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Aide-moi à simplifier un courrier privé adressé à Atsouvi Mékou au sujet de son logement à Tabligbo.",
  "expected": [
    {
      "text": "Atsouvi Mékou",
      "label": "PERSONNE",
      "start": 50,
      "end": 63,
      "sensitive": true
    },
    {
      "text": "Tabligbo",
      "label": "LIEU",
      "start": 91,
      "end": 99,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-081 — FN — holdout_ai_prompt_019

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_019",
  "category": "ai_prompt",
  "entity": {
    "text": "Tabligbo",
    "label": "LIEU",
    "start": 91,
    "end": 99,
    "sensitive": true
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Aide-moi à simplifier un courrier privé adressé à Atsouvi Mékou au sujet de son logement à Tabligbo.",
  "expected": [
    {
      "text": "Atsouvi Mékou",
      "label": "PERSONNE",
      "start": 50,
      "end": 63,
      "sensitive": true
    },
    {
      "text": "Tabligbo",
      "label": "LIEU",
      "start": 91,
      "end": 99,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-082 — FN — holdout_ai_prompt_020

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_020",
  "category": "ai_prompt",
  "entity": {
    "text": "SUP-739582",
    "label": "IDENTIFIANT",
    "start": 55,
    "end": 65,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Convertis cette note en mail : ma référence client est SUP-739582, on me demande de transmettre le lien privé https://example.org/account203/document.",
  "expected": [
    {
      "text": "SUP-739582",
      "label": "IDENTIFIANT",
      "start": 55,
      "end": 65,
      "sensitive": true
    },
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

### regex-083 — FN — holdout_hard_negative_021

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_021",
  "category": "hard_negative",
  "entity": {
    "text": "Notsè",
    "label": "LIEU",
    "start": 29,
    "end": 34,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le cours de géographie relie Notsè à Vogan sur une carte du Togo.",
  "expected": [
    {
      "text": "Notsè",
      "label": "LIEU",
      "start": 29,
      "end": 34,
      "sensitive": false
    },
    {
      "text": "Vogan",
      "label": "LIEU",
      "start": 37,
      "end": 42,
      "sensitive": false
    },
    {
      "text": "Togo",
      "label": "LIEU",
      "start": 60,
      "end": 64,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-084 — FN — holdout_hard_negative_021

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_021",
  "category": "hard_negative",
  "entity": {
    "text": "Vogan",
    "label": "LIEU",
    "start": 37,
    "end": 42,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le cours de géographie relie Notsè à Vogan sur une carte du Togo.",
  "expected": [
    {
      "text": "Notsè",
      "label": "LIEU",
      "start": 29,
      "end": 34,
      "sensitive": false
    },
    {
      "text": "Vogan",
      "label": "LIEU",
      "start": 37,
      "end": 42,
      "sensitive": false
    },
    {
      "text": "Togo",
      "label": "LIEU",
      "start": 60,
      "end": 64,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-085 — FN — holdout_hard_negative_021

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_021",
  "category": "hard_negative",
  "entity": {
    "text": "Togo",
    "label": "LIEU",
    "start": 60,
    "end": 64,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le cours de géographie relie Notsè à Vogan sur une carte du Togo.",
  "expected": [
    {
      "text": "Notsè",
      "label": "LIEU",
      "start": 29,
      "end": 34,
      "sensitive": false
    },
    {
      "text": "Vogan",
      "label": "LIEU",
      "start": 37,
      "end": 42,
      "sensitive": false
    },
    {
      "text": "Togo",
      "label": "LIEU",
      "start": 60,
      "end": 64,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-086 — FN — holdout_hard_negative_022

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_022",
  "category": "hard_negative",
  "entity": {
    "text": "Bassar",
    "label": "LIEU",
    "start": 43,
    "end": 49,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Une brochure décrit les paysages autour de Bassar sans parler d'un habitant précis.",
  "expected": [
    {
      "text": "Bassar",
      "label": "LIEU",
      "start": 43,
      "end": 49,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-087 — FN — holdout_hard_negative_023

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_023",
  "category": "hard_negative",
  "entity": {
    "text": "Tabligbo",
    "label": "LIEU",
    "start": 42,
    "end": 50,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le panneau public indique la direction de Tabligbo.",
  "expected": [
    {
      "text": "Tabligbo",
      "label": "LIEU",
      "start": 42,
      "end": 50,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-088 — FN — holdout_hard_negative_024

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_024",
  "category": "hard_negative",
  "entity": {
    "text": "Ghana",
    "label": "LIEU",
    "start": 32,
    "end": 37,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'exercice compare les ports du Ghana et du Togo.",
  "expected": [
    {
      "text": "Ghana",
      "label": "LIEU",
      "start": 32,
      "end": 37,
      "sensitive": false
    },
    {
      "text": "Togo",
      "label": "LIEU",
      "start": 44,
      "end": 48,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-089 — FN — holdout_hard_negative_024

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_024",
  "category": "hard_negative",
  "entity": {
    "text": "Togo",
    "label": "LIEU",
    "start": 44,
    "end": 48,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'exercice compare les ports du Ghana et du Togo.",
  "expected": [
    {
      "text": "Ghana",
      "label": "LIEU",
      "start": 32,
      "end": 37,
      "sensitive": false
    },
    {
      "text": "Togo",
      "label": "LIEU",
      "start": 44,
      "end": 48,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-090 — FN — holdout_hard_negative_025

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_025",
  "category": "hard_negative",
  "entity": {
    "text": "Totsi",
    "label": "LIEU",
    "start": 24,
    "end": 29,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le guide communal situe Totsi dans l'agglomération de Lomé.",
  "expected": [
    {
      "text": "Totsi",
      "label": "LIEU",
      "start": 24,
      "end": 29,
      "sensitive": false
    },
    {
      "text": "Lomé",
      "label": "LIEU",
      "start": 54,
      "end": 58,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-091 — FN — holdout_hard_negative_025

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_025",
  "category": "hard_negative",
  "entity": {
    "text": "Lomé",
    "label": "LIEU",
    "start": 54,
    "end": 58,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le guide communal situe Totsi dans l'agglomération de Lomé.",
  "expected": [
    {
      "text": "Totsi",
      "label": "LIEU",
      "start": 24,
      "end": 29,
      "sensitive": false
    },
    {
      "text": "Lomé",
      "label": "LIEU",
      "start": 54,
      "end": 58,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-092 — FN — holdout_hard_negative_026

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Mixx",
    "label": "ORGANISATION",
    "start": 32,
    "end": 36,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-093 — FN — holdout_hard_negative_026

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Flooz",
    "label": "ORGANISATION",
    "start": 40,
    "end": 45,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-094 — FN — holdout_hard_negative_027

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_027",
  "category": "hard_negative",
  "entity": {
    "text": "Fabrique des Nuages",
    "label": "ORGANISATION",
    "start": 44,
    "end": 63,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le catalogue public de l'entreprise fictive Fabrique des Nuages ne contient aucune fiche client.",
  "expected": [
    {
      "text": "Fabrique des Nuages",
      "label": "ORGANISATION",
      "start": 44,
      "end": 63,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-095 — FN — holdout_hard_negative_028

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_028",
  "category": "hard_negative",
  "entity": {
    "text": "Cercle des Pirogues",
    "label": "ORGANISATION",
    "start": 49,
    "end": 68,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "La façade porte le nom de l'association inventée Cercle des Pirogues, visible par tout le monde.",
  "expected": [
    {
      "text": "Cercle des Pirogues",
      "label": "ORGANISATION",
      "start": 49,
      "end": 68,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-096 — FN — holdout_hard_negative_035

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_035",
  "category": "hard_negative",
  "entity": {
    "text": "DEMOFR5EXXX",
    "label": "BIC",
    "start": 67,
    "end": 78,
    "sensitive": false
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le code BIC de démonstration publié dans l'annuaire imaginaire est DEMOFR5EXXX.",
  "expected": [
    {
      "text": "DEMOFR5EXXX",
      "label": "BIC",
      "start": 67,
      "end": 78,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-097 — FN — holdout_hard_negative_039

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_039",
  "category": "hard_negative",
  "entity": {
    "text": "Agbodrafo",
    "label": "LIEU",
    "start": 25,
    "end": 34,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "Le dépliant public situe Agbodrafo entre la mer et le lac, sans identifier de domicile.",
  "expected": [
    {
      "text": "Agbodrafo",
      "label": "LIEU",
      "start": 25,
      "end": 34,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### regex-098 — FN — holdout_hard_negative_040

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_040",
  "category": "hard_negative",
  "entity": {
    "text": "Tissage des Brumes",
    "label": "ORGANISATION",
    "start": 21,
    "end": 39,
    "sensitive": false
  },
  "origin": "hors couverture REGEX",
  "mechanism": "absence de détection",
  "text": "L'entreprise fictive Tissage des Brumes présente son catalogue et le téléphone public +228 22 53 80 76.",
  "expected": [
    {
      "text": "Tissage des Brumes",
      "label": "ORGANISATION",
      "start": 21,
      "end": 39,
      "sensitive": false
    },
    {
      "text": "+228 22 53 80 76",
      "label": "TELEPHONE",
      "start": 86,
      "end": 102,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "+228 22 53 80 76",
      "label": "TELEPHONE",
      "start": 86,
      "end": 102,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```

## HYBRID : 22 FP / 19 FN

### hybrid-001 — FN — holdout_identity_009

```json
{
  "kind": "FN",
  "id": "holdout_identity_009",
  "category": "identity",
  "entity": {
    "text": "Basile",
    "label": "PERSONNE",
    "start": 51,
    "end": 57,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "absence de détection",
  "text": "À la fin de sa lettre, mon père a signé simplement Basile. Ne conserve pas cette signature dans l'extrait.",
  "expected": [
    {
      "text": "Basile",
      "label": "PERSONNE",
      "start": 51,
      "end": 57,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### hybrid-002 — FN — holdout_identity_018

```json
{
  "kind": "FN",
  "id": "holdout_identity_018",
  "category": "identity",
  "entity": {
    "text": "22 janvier 1979",
    "label": "DATE_NAISSANCE",
    "start": 46,
    "end": 61,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Pour mon certificat, la date de naissance est 22 janvier 1979. Merci de ne pas l'afficher dans la copie publique.",
  "expected": [
    {
      "text": "22 janvier 1979",
      "label": "DATE_NAISSANCE",
      "start": 46,
      "end": 61,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### hybrid-003 — FP — holdout_identity_024

```json
{
  "kind": "FP",
  "id": "holdout_identity_024",
  "category": "identity",
  "entity": {
    "text": "Passeport",
    "label": "AUTRE",
    "start": 0,
    "end": 9,
    "source": "NER",
    "score": 0.7105382680892944
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Passeport n° LJ5829364\nLe voyageur demande de retirer cette pièce de l'archive partagée.",
  "expected": [
    {
      "text": "LJ5829364",
      "label": "NUMERO_PASSEPORT",
      "start": 13,
      "end": 22,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Passeport",
      "label": "AUTRE",
      "start": 0,
      "end": 9,
      "source": "NER",
      "score": 0.7105382680892944
    },
    {
      "text": "LJ5829364",
      "label": "NUMERO_PASSEPORT",
      "start": 13,
      "end": 22,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Passeport",
      "label": "AUTRE",
      "start": 0,
      "end": 9,
      "score": 0.7105382680892944,
      "source": "NER"
    }
  ]
}
```

### hybrid-004 — FP — holdout_contact_003

```json
{
  "kind": "FP",
  "id": "holdout_contact_003",
  "category": "contact",
  "entity": {
    "text": "SMS",
    "label": "AUTRE",
    "start": 44,
    "end": 47,
    "source": "NER",
    "score": 0.760689914226532
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Je suis en déplacement et je ne lis que les SMS envoyés au +33 (0)7 26 85 49 03.",
  "expected": [
    {
      "text": "+33 (0)7 26 85 49 03",
      "label": "TELEPHONE",
      "start": 59,
      "end": 79,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "SMS",
      "label": "AUTRE",
      "start": 44,
      "end": 47,
      "source": "NER",
      "score": 0.760689914226532
    },
    {
      "text": "+33 (0)7 26 85 49 03",
      "label": "TELEPHONE",
      "start": 59,
      "end": 79,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "SMS",
      "label": "AUTRE",
      "start": 44,
      "end": 47,
      "score": 0.760689914226532,
      "source": "NER"
    }
  ]
}
```

### hybrid-005 — FP — holdout_african_context_002

```json
{
  "kind": "FP",
  "id": "holdout_african_context_002",
  "category": "african_context",
  "entity": {
    "text": "Kokouvi",
    "label": "PERSONNE",
    "start": 14,
    "end": 21,
    "source": "NER",
    "score": 0.7994731068611145
  },
  "origin": "NER",
  "mechanism": "erreur de frontière",
  "text": "À la réunion, Kokouvi Lantam a remis un pli contenant ses résultats médicaux.",
  "expected": [
    {
      "text": "Kokouvi Lantam",
      "label": "PERSONNE",
      "start": 14,
      "end": 28,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Kokouvi",
      "label": "PERSONNE",
      "start": 14,
      "end": 21,
      "source": "NER",
      "score": 0.7994731068611145
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Kokouvi",
      "label": "PERSONNE",
      "start": 14,
      "end": 21,
      "score": 0.7994731068611145,
      "source": "NER"
    }
  ]
}
```

### hybrid-006 — FN — holdout_african_context_002

```json
{
  "kind": "FN",
  "id": "holdout_african_context_002",
  "category": "african_context",
  "entity": {
    "text": "Kokouvi Lantam",
    "label": "PERSONNE",
    "start": 14,
    "end": 28,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "erreur de frontière",
  "text": "À la réunion, Kokouvi Lantam a remis un pli contenant ses résultats médicaux.",
  "expected": [
    {
      "text": "Kokouvi Lantam",
      "label": "PERSONNE",
      "start": 14,
      "end": 28,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Kokouvi",
      "label": "PERSONNE",
      "start": 14,
      "end": 21,
      "source": "NER",
      "score": 0.7994731068611145
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Kokouvi",
      "label": "PERSONNE",
      "start": 14,
      "end": 21,
      "score": 0.7994731068611145,
      "source": "NER"
    }
  ]
}
```

### hybrid-007 — FP — holdout_african_context_012

```json
{
  "kind": "FP",
  "id": "holdout_african_context_012",
  "category": "african_context",
  "entity": {
    "text": "Menuiserie Lune de Cèdre",
    "label": "LIEU",
    "start": 91,
    "end": 115,
    "source": "NER",
    "score": 0.750259518623352
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Le dossier d'apprentissage de Esi Koudémé contient une attestation de son employeur fictif Menuiserie Lune de Cèdre.",
  "expected": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "sensitive": true
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "ORGANISATION",
      "start": 91,
      "end": 115,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "source": "NER",
      "score": 0.9807020425796509
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "LIEU",
      "start": 91,
      "end": 115,
      "source": "NER",
      "score": 0.750259518623352
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "LIEU",
      "start": 91,
      "end": 115,
      "score": 0.750259518623352,
      "source": "NER"
    }
  ]
}
```

### hybrid-008 — FN — holdout_african_context_012

```json
{
  "kind": "FN",
  "id": "holdout_african_context_012",
  "category": "african_context",
  "entity": {
    "text": "Menuiserie Lune de Cèdre",
    "label": "ORGANISATION",
    "start": 91,
    "end": 115,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Le dossier d'apprentissage de Esi Koudémé contient une attestation de son employeur fictif Menuiserie Lune de Cèdre.",
  "expected": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "sensitive": true
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "ORGANISATION",
      "start": 91,
      "end": 115,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Esi Koudémé",
      "label": "PERSONNE",
      "start": 30,
      "end": 41,
      "source": "NER",
      "score": 0.9807020425796509
    },
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "LIEU",
      "start": 91,
      "end": 115,
      "source": "NER",
      "score": 0.750259518623352
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Menuiserie Lune de Cèdre",
      "label": "LIEU",
      "start": 91,
      "end": 115,
      "score": 0.750259518623352,
      "source": "NER"
    }
  ]
}
```

### hybrid-009 — FN — holdout_african_context_013

```json
{
  "kind": "FN",
  "id": "holdout_african_context_013",
  "category": "african_context",
  "entity": {
    "text": "Kpatcha Sondé",
    "label": "PERSONNE",
    "start": 26,
    "end": 39,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "absence de détection",
  "text": "La navette doit récupérer Kpatcha Sondé devant sa maison à Dapaong.",
  "expected": [
    {
      "text": "Kpatcha Sondé",
      "label": "PERSONNE",
      "start": 26,
      "end": 39,
      "sensitive": true
    },
    {
      "text": "Dapaong",
      "label": "LIEU",
      "start": 59,
      "end": 66,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Dapaong",
      "label": "LIEU",
      "start": 59,
      "end": 66,
      "source": "NER",
      "score": 0.9977253079414368
    }
  ],
  "raw_candidates_overlapping": []
}
```

### hybrid-010 — FP — holdout_mobile_money_001

```json
{
  "kind": "FP",
  "id": "holdout_mobile_money_001",
  "category": "mobile_money",
  "entity": {
    "text": "Flooz",
    "label": "AUTRE",
    "start": 13,
    "end": 18,
    "source": "NER",
    "score": 0.8920668363571167
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Sur mon reçu Flooz, le numéro destinataire est +228 96 53 70 28 ; j'ai envoyé 6 800 FCFA.",
  "expected": [
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 13,
      "end": 18,
      "sensitive": false
    },
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 13,
      "end": 18,
      "source": "NER",
      "score": 0.8920668363571167
    },
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 13,
      "end": 18,
      "score": 0.8920668363571167,
      "source": "NER"
    }
  ]
}
```

### hybrid-011 — FN — holdout_mobile_money_001

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_001",
  "category": "mobile_money",
  "entity": {
    "text": "Flooz",
    "label": "ORGANISATION",
    "start": 13,
    "end": 18,
    "sensitive": false
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Sur mon reçu Flooz, le numéro destinataire est +228 96 53 70 28 ; j'ai envoyé 6 800 FCFA.",
  "expected": [
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 13,
      "end": 18,
      "sensitive": false
    },
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 13,
      "end": 18,
      "source": "NER",
      "score": 0.8920668363571167
    },
    {
      "text": "+228 96 53 70 28",
      "label": "TELEPHONE",
      "start": 47,
      "end": 63,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 13,
      "end": 18,
      "score": 0.8920668363571167,
      "source": "NER"
    }
  ]
}
```

### hybrid-012 — FP — holdout_mobile_money_010

```json
{
  "kind": "FP",
  "id": "holdout_mobile_money_010",
  "category": "mobile_money",
  "entity": {
    "text": "SWIFT",
    "label": "AUTRE",
    "start": 8,
    "end": 13,
    "source": "NER",
    "score": 0.8338109850883484
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Le code SWIFT communiqué publiquement par la caisse est FICTBE3C. C'est une valeur fabriquée pour la notice.",
  "expected": [
    {
      "text": "FICTBE3C",
      "label": "BIC",
      "start": 56,
      "end": 64,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "SWIFT",
      "label": "AUTRE",
      "start": 8,
      "end": 13,
      "source": "NER",
      "score": 0.8338109850883484
    },
    {
      "text": "FICTBE3C",
      "label": "BIC",
      "start": 56,
      "end": 64,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "SWIFT",
      "label": "AUTRE",
      "start": 8,
      "end": 13,
      "score": 0.8338109850883484,
      "source": "NER"
    }
  ]
}
```

### hybrid-013 — FN — holdout_mobile_money_020

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_020",
  "category": "mobile_money",
  "entity": {
    "text": "fictfr2bxxx",
    "label": "BIC",
    "start": 57,
    "end": 68,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le carnet privé porte le BIC de ma banque en minuscules, fictfr2bxxx, tel que je l'ai recopié.",
  "expected": [
    {
      "text": "fictfr2bxxx",
      "label": "BIC",
      "start": 57,
      "end": 68,
      "sensitive": true
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### hybrid-014 — FN — holdout_mobile_money_024

```json
{
  "kind": "FN",
  "id": "holdout_mobile_money_024",
  "category": "mobile_money",
  "entity": {
    "text": "TESTTG4DXXX",
    "label": "BIC",
    "start": 65,
    "end": 76,
    "sensitive": false
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le BIC public affiché sur le formulaire de la caisse fictive est TESTTG4DXXX ; je demande seulement de le vérifier.",
  "expected": [
    {
      "text": "TESTTG4DXXX",
      "label": "BIC",
      "start": 65,
      "end": 76,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### hybrid-015 — FP — holdout_technical_005

```json
{
  "kind": "FP",
  "id": "holdout_technical_005",
  "category": "technical",
  "entity": {
    "text": "MAC",
    "label": "AUTRE",
    "start": 9,
    "end": 12,
    "source": "NER",
    "score": 0.8472704887390137
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Voici la MAC de mon appareil personnel : 02:53:8A:29:4C:70. Elle accompagne la demande de garantie.",
  "expected": [
    {
      "text": "02:53:8A:29:4C:70",
      "label": "ADRESSE_MAC",
      "start": 41,
      "end": 58,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "MAC",
      "label": "AUTRE",
      "start": 9,
      "end": 12,
      "source": "NER",
      "score": 0.8472704887390137
    },
    {
      "text": "02:53:8A:29:4C:70",
      "label": "ADRESSE_MAC",
      "start": 41,
      "end": 58,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "MAC",
      "label": "AUTRE",
      "start": 9,
      "end": 12,
      "score": 0.8472704887390137,
      "source": "NER"
    }
  ]
}
```

### hybrid-016 — FP — holdout_technical_014

```json
{
  "kind": "FP",
  "id": "holdout_technical_014",
  "category": "technical",
  "entity": {
    "text": "DemoSandbox203_QwErTy5829",
    "label": "AUTRE",
    "start": 29,
    "end": 54,
    "source": "NER",
    "score": 0.8713425993919373
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Clé API de mon bac à sable : DemoSandbox203_QwErTy5829. Le libellé est séparé de la valeur par quelques mots.",
  "expected": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "CLE_API",
      "start": 29,
      "end": 54,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "AUTRE",
      "start": 29,
      "end": 54,
      "source": "NER",
      "score": 0.8713425993919373
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "AUTRE",
      "start": 29,
      "end": 54,
      "score": 0.8713425993919373,
      "source": "NER"
    }
  ]
}
```

### hybrid-017 — FN — holdout_technical_014

```json
{
  "kind": "FN",
  "id": "holdout_technical_014",
  "category": "technical",
  "entity": {
    "text": "DemoSandbox203_QwErTy5829",
    "label": "CLE_API",
    "start": 29,
    "end": 54,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "erreur de label",
  "text": "Clé API de mon bac à sable : DemoSandbox203_QwErTy5829. Le libellé est séparé de la valeur par quelques mots.",
  "expected": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "CLE_API",
      "start": 29,
      "end": 54,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "AUTRE",
      "start": 29,
      "end": 54,
      "source": "NER",
      "score": 0.8713425993919373
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "DemoSandbox203_QwErTy5829",
      "label": "AUTRE",
      "start": 29,
      "end": 54,
      "score": 0.8713425993919373,
      "source": "NER"
    }
  ]
}
```

### hybrid-018 — FP — holdout_technical_016

```json
{
  "kind": "FP",
  "id": "holdout_technical_016",
  "category": "technical",
  "entity": {
    "text": "JSON",
    "label": "AUTRE",
    "start": 22,
    "end": 26,
    "source": "NER",
    "score": 0.9271491765975952
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Dans ma configuration JSON, \"token\": \"JsonDemo203_UiOpAs7392\" est une donnée privée.",
  "expected": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "TOKEN_SECRET",
      "start": 38,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "JSON",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "source": "NER",
      "score": 0.9271491765975952
    },
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "AUTRE",
      "start": 38,
      "end": 60,
      "source": "NER",
      "score": 0.9756020307540894
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "JSON",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "score": 0.9271491765975952,
      "source": "NER"
    }
  ]
}
```

### hybrid-019 — FP — holdout_technical_016

```json
{
  "kind": "FP",
  "id": "holdout_technical_016",
  "category": "technical",
  "entity": {
    "text": "JsonDemo203_UiOpAs7392",
    "label": "AUTRE",
    "start": 38,
    "end": 60,
    "source": "NER",
    "score": 0.9756020307540894
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Dans ma configuration JSON, \"token\": \"JsonDemo203_UiOpAs7392\" est une donnée privée.",
  "expected": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "TOKEN_SECRET",
      "start": 38,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "JSON",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "source": "NER",
      "score": 0.9271491765975952
    },
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "AUTRE",
      "start": 38,
      "end": 60,
      "source": "NER",
      "score": 0.9756020307540894
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "AUTRE",
      "start": 38,
      "end": 60,
      "score": 0.9756020307540894,
      "source": "NER"
    }
  ]
}
```

### hybrid-020 — FN — holdout_technical_016

```json
{
  "kind": "FN",
  "id": "holdout_technical_016",
  "category": "technical",
  "entity": {
    "text": "JsonDemo203_UiOpAs7392",
    "label": "TOKEN_SECRET",
    "start": 38,
    "end": 60,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "erreur de label",
  "text": "Dans ma configuration JSON, \"token\": \"JsonDemo203_UiOpAs7392\" est une donnée privée.",
  "expected": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "TOKEN_SECRET",
      "start": 38,
      "end": 60,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "JSON",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "source": "NER",
      "score": 0.9271491765975952
    },
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "AUTRE",
      "start": 38,
      "end": 60,
      "source": "NER",
      "score": 0.9756020307540894
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "JsonDemo203_UiOpAs7392",
      "label": "AUTRE",
      "start": 38,
      "end": 60,
      "score": 0.9756020307540894,
      "source": "NER"
    }
  ]
}
```

### hybrid-021 — FP — holdout_ai_prompt_002

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Komivi Dagnon",
    "label": "ORGANISATION",
    "start": 45,
    "end": 58,
    "source": "NER",
    "score": 0.9072921872138977
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "source": "NER",
      "score": 0.9072921872138977
    },
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "source": "NER",
      "score": 0.8823732137680054
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "source": "NER",
      "score": 0.8149553537368774
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "score": 0.9072921872138977,
      "source": "NER"
    }
  ]
}
```

### hybrid-022 — FP — holdout_ai_prompt_002

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Mosaïque des",
    "label": "ORGANISATION",
    "start": 77,
    "end": 89,
    "source": "NER",
    "score": 0.8823732137680054
  },
  "origin": "NER",
  "mechanism": "erreur de frontière",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "source": "NER",
      "score": 0.9072921872138977
    },
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "source": "NER",
      "score": 0.8823732137680054
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "source": "NER",
      "score": 0.8149553537368774
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "score": 0.8823732137680054,
      "source": "NER"
    }
  ]
}
```

### hybrid-023 — FP — holdout_ai_prompt_002

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Rives",
    "label": "LIEU",
    "start": 90,
    "end": 95,
    "source": "NER",
    "score": 0.8149553537368774
  },
  "origin": "NER",
  "mechanism": "frontière et label",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "source": "NER",
      "score": 0.9072921872138977
    },
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "source": "NER",
      "score": 0.8823732137680054
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "source": "NER",
      "score": 0.8149553537368774
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "score": 0.8149553537368774,
      "source": "NER"
    }
  ]
}
```

### hybrid-024 — FN — holdout_ai_prompt_002

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Komivi Dagnon",
    "label": "PERSONNE",
    "start": 45,
    "end": 58,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "source": "NER",
      "score": 0.9072921872138977
    },
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "source": "NER",
      "score": 0.8823732137680054
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "source": "NER",
      "score": 0.8149553537368774
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "score": 0.9072921872138977,
      "source": "NER"
    }
  ]
}
```

### hybrid-025 — FN — holdout_ai_prompt_002

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_002",
  "category": "ai_prompt",
  "entity": {
    "text": "Mosaïque des Rives",
    "label": "ORGANISATION",
    "start": 77,
    "end": 95,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "frontière et label",
  "text": "Je joins un extrait de mon contrat : salarié Komivi Dagnon, employeur fictif Mosaïque des Rives. Résume uniquement les horaires.",
  "expected": [
    {
      "text": "Komivi Dagnon",
      "label": "PERSONNE",
      "start": 45,
      "end": 58,
      "sensitive": true
    },
    {
      "text": "Mosaïque des Rives",
      "label": "ORGANISATION",
      "start": 77,
      "end": 95,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Komivi Dagnon",
      "label": "ORGANISATION",
      "start": 45,
      "end": 58,
      "source": "NER",
      "score": 0.9072921872138977
    },
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "source": "NER",
      "score": 0.8823732137680054
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "source": "NER",
      "score": 0.8149553537368774
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Mosaïque des",
      "label": "ORGANISATION",
      "start": 77,
      "end": 89,
      "score": 0.8823732137680054,
      "source": "NER"
    },
    {
      "text": "Rives",
      "label": "LIEU",
      "start": 90,
      "end": 95,
      "score": 0.8149553537368774,
      "source": "NER"
    }
  ]
}
```

### hybrid-026 — FP — holdout_ai_prompt_012

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_012",
  "category": "ai_prompt",
  "entity": {
    "text": "Hana",
    "label": "LIEU",
    "start": 74,
    "end": 78,
    "source": "NER",
    "score": 0.7504389882087708
  },
  "origin": "NER",
  "mechanism": "frontière et label",
  "text": "Prépare un message pour ma banque : compte bancaire CB-5829374, titulaire Hanaë Montclar, demande de changement d'adresse.",
  "expected": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "sensitive": true
    },
    {
      "text": "Hanaë Montclar",
      "label": "PERSONNE",
      "start": 74,
      "end": 88,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "source": "REGEX",
      "score": 1.0
    },
    {
      "text": "Hana",
      "label": "LIEU",
      "start": 74,
      "end": 78,
      "source": "NER",
      "score": 0.7504389882087708
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Hana",
      "label": "LIEU",
      "start": 74,
      "end": 78,
      "score": 0.7504389882087708,
      "source": "NER"
    }
  ]
}
```

### hybrid-027 — FN — holdout_ai_prompt_012

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_012",
  "category": "ai_prompt",
  "entity": {
    "text": "Hanaë Montclar",
    "label": "PERSONNE",
    "start": 74,
    "end": 88,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "frontière et label",
  "text": "Prépare un message pour ma banque : compte bancaire CB-5829374, titulaire Hanaë Montclar, demande de changement d'adresse.",
  "expected": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "sensitive": true
    },
    {
      "text": "Hanaë Montclar",
      "label": "PERSONNE",
      "start": 74,
      "end": 88,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "CB-5829374",
      "label": "NUMERO_COMPTE",
      "start": 52,
      "end": 62,
      "source": "REGEX",
      "score": 1.0
    },
    {
      "text": "Hana",
      "label": "LIEU",
      "start": 74,
      "end": 78,
      "source": "NER",
      "score": 0.7504389882087708
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Hana",
      "label": "LIEU",
      "start": 74,
      "end": 78,
      "score": 0.7504389882087708,
      "source": "NER"
    }
  ]
}
```

### hybrid-028 — FP — holdout_ai_prompt_013

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_013",
  "category": "ai_prompt",
  "entity": {
    "text": "Rucher des Collines",
    "label": "PERSONNE",
    "start": 104,
    "end": 123,
    "source": "NER",
    "score": 0.9838508367538452
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Peux-tu reformuler ma demande de pension ? Le document cite Boni Tchagna et son ancien employeur fictif Rucher des Collines.",
  "expected": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "sensitive": true
    },
    {
      "text": "Rucher des Collines",
      "label": "ORGANISATION",
      "start": 104,
      "end": 123,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "source": "NER",
      "score": 0.9969167709350586
    },
    {
      "text": "Rucher des Collines",
      "label": "PERSONNE",
      "start": 104,
      "end": 123,
      "source": "NER",
      "score": 0.9838508367538452
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Rucher des Collines",
      "label": "PERSONNE",
      "start": 104,
      "end": 123,
      "score": 0.9838508367538452,
      "source": "NER"
    }
  ]
}
```

### hybrid-029 — FN — holdout_ai_prompt_013

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_013",
  "category": "ai_prompt",
  "entity": {
    "text": "Rucher des Collines",
    "label": "ORGANISATION",
    "start": 104,
    "end": 123,
    "sensitive": true
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Peux-tu reformuler ma demande de pension ? Le document cite Boni Tchagna et son ancien employeur fictif Rucher des Collines.",
  "expected": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "sensitive": true
    },
    {
      "text": "Rucher des Collines",
      "label": "ORGANISATION",
      "start": 104,
      "end": 123,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "Boni Tchagna",
      "label": "PERSONNE",
      "start": 60,
      "end": 72,
      "source": "NER",
      "score": 0.9969167709350586
    },
    {
      "text": "Rucher des Collines",
      "label": "PERSONNE",
      "start": 104,
      "end": 123,
      "source": "NER",
      "score": 0.9838508367538452
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Rucher des Collines",
      "label": "PERSONNE",
      "start": 104,
      "end": 123,
      "score": 0.9838508367538452,
      "source": "NER"
    }
  ]
}
```

### hybrid-030 — FP — holdout_ai_prompt_020

```json
{
  "kind": "FP",
  "id": "holdout_ai_prompt_020",
  "category": "ai_prompt",
  "entity": {
    "text": "SUP-",
    "label": "AUTRE",
    "start": 55,
    "end": 59,
    "source": "NER",
    "score": 0.9131801128387451
  },
  "origin": "NER",
  "mechanism": "frontière et label",
  "text": "Convertis cette note en mail : ma référence client est SUP-739582, on me demande de transmettre le lien privé https://example.org/account203/document.",
  "expected": [
    {
      "text": "SUP-739582",
      "label": "IDENTIFIANT",
      "start": 55,
      "end": 65,
      "sensitive": true
    },
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "SUP-",
      "label": "AUTRE",
      "start": 55,
      "end": 59,
      "source": "NER",
      "score": 0.9131801128387451
    },
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "SUP-",
      "label": "AUTRE",
      "start": 55,
      "end": 59,
      "score": 0.9131801128387451,
      "source": "NER"
    }
  ]
}
```

### hybrid-031 — FN — holdout_ai_prompt_020

```json
{
  "kind": "FN",
  "id": "holdout_ai_prompt_020",
  "category": "ai_prompt",
  "entity": {
    "text": "SUP-739582",
    "label": "IDENTIFIANT",
    "start": 55,
    "end": 65,
    "sensitive": true
  },
  "origin": "REGEX attendu",
  "mechanism": "frontière et label",
  "text": "Convertis cette note en mail : ma référence client est SUP-739582, on me demande de transmettre le lien privé https://example.org/account203/document.",
  "expected": [
    {
      "text": "SUP-739582",
      "label": "IDENTIFIANT",
      "start": 55,
      "end": 65,
      "sensitive": true
    },
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "sensitive": true
    }
  ],
  "predicted": [
    {
      "text": "SUP-",
      "label": "AUTRE",
      "start": 55,
      "end": 59,
      "source": "NER",
      "score": 0.9131801128387451
    },
    {
      "text": "https://example.org/account203/document",
      "label": "URL",
      "start": 110,
      "end": 149,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "SUP-",
      "label": "AUTRE",
      "start": 55,
      "end": 59,
      "score": 0.9131801128387451,
      "source": "NER"
    }
  ]
}
```

### hybrid-032 — FP — holdout_hard_negative_003

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_003",
  "category": "hard_negative",
  "entity": {
    "text": "HTTP",
    "label": "AUTRE",
    "start": 19,
    "end": 23,
    "source": "NER",
    "score": 0.9972444772720337
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Un serveur renvoie HTTP 429 après un grand nombre de requêtes.",
  "expected": [],
  "predicted": [
    {
      "text": "HTTP",
      "label": "AUTRE",
      "start": 19,
      "end": 23,
      "source": "NER",
      "score": 0.9972444772720337
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "HTTP",
      "label": "AUTRE",
      "start": 19,
      "end": 23,
      "score": 0.9972444772720337,
      "source": "NER"
    }
  ]
}
```

### hybrid-033 — FP — holdout_hard_negative_011

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_011",
  "category": "hard_negative",
  "entity": {
    "text": "BIC",
    "label": "AUTRE",
    "start": 41,
    "end": 44,
    "source": "NER",
    "score": 0.8322583436965942
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Le texte d'aide explique ce que signifie BIC sans donner de code bancaire.",
  "expected": [],
  "predicted": [
    {
      "text": "BIC",
      "label": "AUTRE",
      "start": 41,
      "end": 44,
      "source": "NER",
      "score": 0.8322583436965942
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "BIC",
      "label": "AUTRE",
      "start": 41,
      "end": 44,
      "score": 0.8322583436965942,
      "source": "NER"
    }
  ]
}
```

### hybrid-034 — FP — holdout_hard_negative_026

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Mixx",
    "label": "AUTRE",
    "start": 32,
    "end": 36,
    "source": "NER",
    "score": 0.8762426376342773
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "source": "NER",
      "score": 0.8762426376342773
    },
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "source": "NER",
      "score": 0.8846904039382935
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "score": 0.8762426376342773,
      "source": "NER"
    }
  ]
}
```

### hybrid-035 — FP — holdout_hard_negative_026

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Flooz",
    "label": "AUTRE",
    "start": 40,
    "end": 45,
    "source": "NER",
    "score": 0.8846904039382935
  },
  "origin": "NER",
  "mechanism": "erreur de label",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "source": "NER",
      "score": 0.8762426376342773
    },
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "source": "NER",
      "score": 0.8846904039382935
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "score": 0.8846904039382935,
      "source": "NER"
    }
  ]
}
```

### hybrid-036 — FN — holdout_hard_negative_026

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Mixx",
    "label": "ORGANISATION",
    "start": 32,
    "end": 36,
    "sensitive": false
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "source": "NER",
      "score": 0.8762426376342773
    },
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "source": "NER",
      "score": 0.8846904039382935
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "score": 0.8762426376342773,
      "source": "NER"
    }
  ]
}
```

### hybrid-037 — FN — holdout_hard_negative_026

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_026",
  "category": "hard_negative",
  "entity": {
    "text": "Flooz",
    "label": "ORGANISATION",
    "start": 40,
    "end": 45,
    "sensitive": false
  },
  "origin": "NER attendu",
  "mechanism": "erreur de label",
  "text": "Une notice pédagogique présente Mixx et Flooz comme exemples de services de paiement.",
  "expected": [
    {
      "text": "Mixx",
      "label": "ORGANISATION",
      "start": 32,
      "end": 36,
      "sensitive": false
    },
    {
      "text": "Flooz",
      "label": "ORGANISATION",
      "start": 40,
      "end": 45,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "Mixx",
      "label": "AUTRE",
      "start": 32,
      "end": 36,
      "source": "NER",
      "score": 0.8762426376342773
    },
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "source": "NER",
      "score": 0.8846904039382935
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "Flooz",
      "label": "AUTRE",
      "start": 40,
      "end": 45,
      "score": 0.8846904039382935,
      "source": "NER"
    }
  ]
}
```

### hybrid-038 — FP — holdout_hard_negative_034

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_034",
  "category": "hard_negative",
  "entity": {
    "text": "MAC",
    "label": "AUTRE",
    "start": 13,
    "end": 16,
    "source": "NER",
    "score": 0.9338139891624451
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "La valeur de MAC 02:00:00:00:02:03 illustre un format dans le manuel.",
  "expected": [
    {
      "text": "02:00:00:00:02:03",
      "label": "ADRESSE_MAC",
      "start": 17,
      "end": 34,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "MAC",
      "label": "AUTRE",
      "start": 13,
      "end": 16,
      "source": "NER",
      "score": 0.9338139891624451
    },
    {
      "text": "02:00:00:00:02:03",
      "label": "ADRESSE_MAC",
      "start": 17,
      "end": 34,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "MAC",
      "label": "AUTRE",
      "start": 13,
      "end": 16,
      "score": 0.9338139891624451,
      "source": "NER"
    }
  ]
}
```

### hybrid-039 — FN — holdout_hard_negative_035

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_035",
  "category": "hard_negative",
  "entity": {
    "text": "DEMOFR5EXXX",
    "label": "BIC",
    "start": 67,
    "end": 78,
    "sensitive": false
  },
  "origin": "REGEX attendu",
  "mechanism": "absence de détection",
  "text": "Le code BIC de démonstration publié dans l'annuaire imaginaire est DEMOFR5EXXX.",
  "expected": [
    {
      "text": "DEMOFR5EXXX",
      "label": "BIC",
      "start": 67,
      "end": 78,
      "sensitive": false
    }
  ],
  "predicted": [],
  "raw_candidates_overlapping": []
}
```

### hybrid-040 — FP — holdout_hard_negative_036

```json
{
  "kind": "FP",
  "id": "holdout_hard_negative_036",
  "category": "hard_negative",
  "entity": {
    "text": "UUID",
    "label": "AUTRE",
    "start": 22,
    "end": 26,
    "source": "NER",
    "score": 0.9006144404411316
  },
  "origin": "NER",
  "mechanism": "détection sans annotation",
  "text": "Le tutoriel affiche l'UUID 00000203-0000-4000-8000-000000000203 comme valeur pédagogique.",
  "expected": [
    {
      "text": "00000203-0000-4000-8000-000000000203",
      "label": "UUID",
      "start": 27,
      "end": 63,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "UUID",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "source": "NER",
      "score": 0.9006144404411316
    },
    {
      "text": "00000203-0000-4000-8000-000000000203",
      "label": "UUID",
      "start": 27,
      "end": 63,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": [
    {
      "text": "UUID",
      "label": "AUTRE",
      "start": 22,
      "end": 26,
      "score": 0.9006144404411316,
      "source": "NER"
    }
  ]
}
```

### hybrid-041 — FN — holdout_hard_negative_040

```json
{
  "kind": "FN",
  "id": "holdout_hard_negative_040",
  "category": "hard_negative",
  "entity": {
    "text": "Tissage des Brumes",
    "label": "ORGANISATION",
    "start": 21,
    "end": 39,
    "sensitive": false
  },
  "origin": "NER attendu",
  "mechanism": "absence de détection",
  "text": "L'entreprise fictive Tissage des Brumes présente son catalogue et le téléphone public +228 22 53 80 76.",
  "expected": [
    {
      "text": "Tissage des Brumes",
      "label": "ORGANISATION",
      "start": 21,
      "end": 39,
      "sensitive": false
    },
    {
      "text": "+228 22 53 80 76",
      "label": "TELEPHONE",
      "start": 86,
      "end": 102,
      "sensitive": false
    }
  ],
  "predicted": [
    {
      "text": "+228 22 53 80 76",
      "label": "TELEPHONE",
      "start": 86,
      "end": 102,
      "source": "REGEX",
      "score": 1.0
    }
  ],
  "raw_candidates_overlapping": []
}
```
