const PATIENTS = [
 {
  "id": "CXR794",
  "image": "794_IM-2331-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The lungs are clear.",
      "claims": []
     },
     {
      "text": "There is no evidence of pleural effusion.",
      "claims": []
     },
     {
      "text": "The cardiomediastinal silhouette is within normal limits.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute pulmonary disease.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [
   {
    "finding": "opacity",
    "p": 0.314,
    "agrees": false
   }
  ],
  "radiologist": {
   "Findings": "Normal heart size and mediastinal contours. Lungs are clear. There is no pneumothorax or pleural effusion. Postoperative changes seen in the left humerus. No acute bony abnormalities.",
   "Impression": "No acute cardiopulmonary process. ."
  },
  "missed": []
 },
 {
  "id": "CXR3848",
  "image": "3848_IM-1946-1001-0001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "There is cardiomegaly, specifically the heart is enlarged, possibly accentuated due to low lung volumes.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.341,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "There is mild pulmonary vascular congestion.",
      "claims": []
     },
     {
      "text": "There is left lung base opacification which is in the differential of atelectasis versus small left pleural effusion versus infiltrate.",
      "claims": [
       {
        "finding": "effusion",
        "p": 0.2,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "atelectasis",
        "p": 0.318,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "opacity",
        "p": 0.422,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "There are no definite acute bony abnormalities.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Cardiomegaly with mild pulmonary vascular congestion.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.341,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "Right lung is clear.",
      "claims": []
     },
     {
      "text": "Left lung base opacification with atelectasis versus small pleural effusion versus infiltrate, further evaluation with chest CT is recommended.",
      "claims": [
       {
        "finding": "effusion",
        "p": 0.2,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "atelectasis",
        "p": 0.318,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "opacity",
        "p": 0.422,
        "doubt": false,
        "agrees": false
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart size is moderate to severely enlarged. There is prominence of the central pulmonary XXXX suggesting pulmonary artery hypertension. There has been removal of the right-sided PICC line. There is persistent left basilar airspace opacity with left costophrenic XXXX blunting which is not evident on the lateral exam. There are mild degenerative changes of the spine. There is no pneumothorax.",
   "Impression": "Moderate-to-severe cardiomegaly with probable pulmonary artery hypertension. Persistent left basilar opacity without significant effusion."
  },
  "missed": []
 },
 {
  "id": "CXR1423",
  "image": "1423_IM-0270-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The heart size is normal.",
      "claims": []
     },
     {
      "text": "The mediastinum is unremarkable.",
      "claims": []
     },
     {
      "text": "The lungs are clear.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Normal radiographic examination of the chest.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Heart size upper limits normal. Vascularity normal.Calcified breast implants obscure some detail. Lungs are clear. Vascular calcifications aorta. No pleural effusions or pneumothoraces.",
   "Impression": "Borderline cardiomegaly, otherwise unremarkable exam."
  },
  "missed": [
   "cardiomegaly"
  ]
 },
 {
  "id": "CXR557",
  "image": "557_IM-2157-2001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The lungs are clear.",
      "claims": []
     },
     {
      "text": "The cardiomediastinal silhouette is within normal limits.",
      "claims": []
     },
     {
      "text": "No pleural effusion or pneumothorax is identified.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary abnormality.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The cardiomediastinal silhouette is normal in size and appearance. There is no pneumothorax or pleural effusion. The lung zones are clear. There are no bony abnormalities",
   "Impression": "Unremarkable chest."
  },
  "missed": []
 },
 {
  "id": "CXR14",
  "image": "14_IM-0256-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The heart is normal in size and contour.",
      "claims": []
     },
     {
      "text": "There is no mediastinal widening.",
      "claims": []
     },
     {
      "text": "There is no pleural effusion or pneumothorax.",
      "claims": []
     },
     {
      "text": "The lungs are otherwise clear.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary disease.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Heart size within normal limits, stable mediastinal and hilar contours. Mild hyperinflation appears similar to prior. No focal alveolar consolidation, no definite pleural effusion seen. Scattered chronic appearing irregular interstitial markings, no typical findings of pulmonary edema.",
   "Impression": "No acute findings"
  },
  "missed": [
   "emphysema"
  ]
 },
 {
  "id": "CXR619",
  "image": "619_IM-2202-1002.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size and mediastinal contours appear within normal limits.",
      "claims": []
     },
     {
      "text": "No focal consolidation, pneumothorax or pleural effusion.",
      "claims": []
     },
     {
      "text": "No acute bony findings.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary findings.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "There has been interval sternotomy with intact midline sternotomy XXXX. The heart is near top normal in size with unfolding of the aorta. The lungs are grossly clear with no focal airspace opacity, pleural effusion, or pneumothorax. The osseous structures are grossly normal.",
   "Impression": "Cardiomegaly, however no acute cardiopulmonary findings."
  },
  "missed": []
 },
 {
  "id": "CXR2047",
  "image": "2047_IM-0688-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size and mediastinal contour are within normal limits.",
      "claims": []
     },
     {
      "text": "The lungs are clear, without evidence of infiltrate.",
      "claims": []
     },
     {
      "text": "There is no pneumothorax or effusion.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary process.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Large calcified granuloma in the right lower lobe is unchanged. No pneumothorax. Heart size is normal. No large pleural effusions. No focal airspace opacification.",
   "Impression": "No acute cardiopulmonary abnormalities."
  },
  "missed": [
   "granuloma"
  ]
 },
 {
  "id": "CXR3348",
  "image": "3348_IM-1605-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Cardiac silhouette is enlarged.",
      "claims": []
     },
     {
      "text": "The pulmonary vasculature is normal.",
      "claims": []
     },
     {
      "text": "Lungs are clear.",
      "claims": []
     },
     {
      "text": "There is no pleural effusion or pneumothorax.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Cardiomegaly.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.543,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "No acute cardiopulmonary abnormalities.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [
   {
    "finding": "effusion",
    "p": 0.32,
    "agrees": false
   },
   {
    "finding": "atelectasis",
    "p": 0.409,
    "agrees": false
   },
   {
    "finding": "opacity",
    "p": 0.51,
    "agrees": false
   }
  ],
  "radiologist": {
   "Findings": "Stable cardiomegaly. The lungs are clear. Stable left lung base calcifications. No focal consolidations. No pneumothorax or pleural effusions. The XXXX are intact.",
   "Impression": "No acute cardiopulmonary abnormalities. Stable cardiomegaly."
  },
  "missed": []
 },
 {
  "id": "CXR2069",
  "image": "2069_IM-0702-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The lungs are clear.",
      "claims": []
     },
     {
      "text": "There is no pleural effusion or pneumothorax.",
      "claims": []
     },
     {
      "text": "The heart and mediastinum are normal.",
      "claims": []
     },
     {
      "text": "The skeletal structures are normal.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute pulmonary disease.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Heart size normal. Lungs are clear. XXXX are normal. No pneumonia, effusions, edema, pneumothorax, adenopathy, nodules or masses.",
   "Impression": "Normal chest"
  },
  "missed": []
 },
 {
  "id": "CXR3570",
  "image": "3570_IM-1754-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size within normal limits.",
      "claims": []
     },
     {
      "text": "Left basilar airspace disease.",
      "claims": [
       {
        "finding": "opacity",
        "p": 0.342,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "No pneumothorax or pleural effusion.",
      "claims": []
     },
     {
      "text": "Elevated right hemidiaphragm.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Left basilar airspace disease, probably atelectasis.",
      "claims": [
       {
        "finding": "atelectasis",
        "p": 0.251,
        "doubt": false,
        "agrees": true
       },
       {
        "finding": "opacity",
        "p": 0.342,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "No focal air space consolidation.",
      "claims": []
     },
     {
      "text": "Elevated right hemidiaphragm.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Normal heart size mediastinal contours. Subsegmental atelectasis versus scarring in the right midlung and left lower lobe. No focal airspace disease. No pleural effusion or pneumothorax. Low lung volumes. Visualized bony structures are unremarkable in appearance.",
   "Impression": "1. Low lung volumes with patchy bilateral scarring versus atelectasis. 2. Otherwise, no acute or XXXX pulmonary abnormality."
  },
  "missed": [
   "scarring"
  ]
 },
 {
  "id": "CXR699",
  "image": "699_IM-2263-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Cardiomediastinal silhouette is stable.",
      "claims": []
     },
     {
      "text": "Left upper lobe granuloma.",
      "claims": [
       {
        "finding": "granuloma",
        "p": 0.151,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "No focal consolidation, pneumothorax, or large pleural effusion.",
      "claims": []
     },
     {
      "text": "Stable mild skeletal deformity.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary abnormality.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "Stable enlargement of the cardiac silhouette, stable mediastinal contours. Increased interstitial markings in the central lungs and bases, right greater than left. XXXX opacity on the lateral view over the heart also present on the previous exam suggesting chronic subsegmental atelectasis or scarring. No definite pleural effusion seen.",
   "Impression": "Cardiomegaly and increased interstitial opacities which may be compatible with mild pulmonary edema, differential diagnosis includes infection, inflammation, aspiration"
  },
  "missed": [
   "atelectasis",
   "cardiomegaly",
   "edema",
   "opacity",
   "scarring"
  ]
 },
 {
  "id": "CXR1678",
  "image": "1678_IM-0447-0001-0001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "There has been interval placement of a pigtail catheter into the right pleural space.",
      "claims": []
     },
     {
      "text": "There remains a moderate-sized right pleural effusion.",
      "claims": [
       {
        "finding": "effusion",
        "p": 0.156,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "There is no visible evidence of apical pneumothorax.",
      "claims": []
     },
     {
      "text": "There is no visible pleural effusion on the left.",
      "claims": []
     },
     {
      "text": "There is no focal air space opacity to suggest a pulmonary infiltrate.",
      "claims": []
     },
     {
      "text": "There is no visible large free pleural effusion seen on the left.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Right chest effusion and effusion.",
      "claims": [
       {
        "finding": "effusion",
        "p": 0.156,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "Possible atelectasis or infiltrate in the left lower lung.",
      "claims": [
       {
        "finding": "atelectasis",
        "p": 0.267,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "opacity",
        "p": 0.354,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart is normal in size. The mediastinum is stable. Right chest XXXX tip is again seen at the cavoatrial junction. There is no pneumothorax. There is again elevation of right hemidiaphragm with right-sided pleural effusion. Vague opacities are noted in the right upper lobe, XXXX from prior study. These may be related to overlying rib lesions versus true pulmonary nodules. The left lung appears grossly clear. Drainage catheter seen overlying the right upper quadrant.",
   "Impression": "1. Redemonstration of elevated right hemidiaphragm with associated basilar airspace disease and effusion. 2. Ill-defined XXXX right upper lung opacities, possibly related to superimposed rib lesions versus developing pulmonary nodules. Further imaging XXXX of the chest may be indicated."
  },
  "missed": [
   "nodule"
  ]
 },
 {
  "id": "CXR3735",
  "image": "3735_IM-1866-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size and mediastinal contour are within normal limits.",
      "claims": []
     },
     {
      "text": "The lungs are clear.",
      "claims": []
     },
     {
      "text": "No pneumothorax or pleural effusion.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary process.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The cardiac contours are normal. Atherosclerotic aorta. The lungs are clear. Thoracic spondylosis.",
   "Impression": "No acute process."
  },
  "missed": []
 },
 {
  "id": "CXR3189",
  "image": "3189_IM-1505-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Cardiomediastinal silhouette and pulmonary vasculature are within normal limits in size.",
      "claims": []
     },
     {
      "text": "Lungs are clear.",
      "claims": []
     },
     {
      "text": "No focal consolidation, pleural effusion, or pneumothorax.",
      "claims": []
     },
     {
      "text": "Bony structures are intact.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary process.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart is normal in size. The mediastinum is unremarkable. The lungs are hypoinflated but grossly clear.",
   "Impression": "No acute disease."
  },
  "missed": []
 },
 {
  "id": "CXR591",
  "image": "591_IM-2186-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The heart size and cardiomediastinal silhouette are within normal limits for contour.",
      "claims": []
     },
     {
      "text": "There are calcified granulomas identified in the left lower lung.",
      "claims": [
       {
        "finding": "granuloma",
        "p": 0.118,
        "doubt": true,
        "agrees": true
       }
      ]
     },
     {
      "text": "There is no focal airspace opacity, pleural effusion, or pneumothorax.",
      "claims": []
     },
     {
      "text": "There are no acute bony abnormalities identified.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary abnormalities identified..",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The cardiomediastinal silhouette is within normal limits. The lungs are clear without areas of focal consolidation. There is a calcified granuloma within the left lung base. There is suggestion of a deep sulcus sign on the right. No definite pleural line of pneumothorax visualized. There is age-indeterminate wedging of several midthoracic vertebral bodies.",
   "Impression": "1. No acute cardiopulmonary process. 2. Age-indeterminate wedging of several midthoracic vertebral bodies."
  },
  "missed": []
 },
 {
  "id": "CXR3803",
  "image": "3803_IM-1913-3001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size is normal.",
      "claims": []
     },
     {
      "text": "Lungs are hyperexpanded.",
      "claims": [
       {
        "finding": "emphysema",
        "p": 0.152,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "No pleural effusion or pneumothorax.",
      "claims": []
     },
     {
      "text": "No acute bony abnormality.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Hyperinflated lungs, consistent with emphysema.",
      "claims": [
       {
        "finding": "emphysema",
        "p": 0.152,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "No acute abnormality.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [
   {
    "finding": "opacity",
    "p": 0.355,
    "agrees": false
   }
  ],
  "radiologist": {
   "Findings": "The heart size and cardiomediastinal silhouette are normal. The aorta is tortuous and atherosclerotic. The lungs are hyperexpanded with flattening of hemidiaphragms and increased retrosternal airspace. There is no focal airspace opacity, pleural effusion, or pneumothorax. There are degenerative changes in the thoracic spine.",
   "Impression": "1. No acute cardiopulmonary finding. 2. Emphysema and atherosclerosis."
  },
  "missed": []
 },
 {
  "id": "CXR738",
  "image": "738_IM-2296-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The lungs appear clear.",
      "claims": []
     },
     {
      "text": "Normal cardiomediastinal silhouette.",
      "claims": []
     },
     {
      "text": "No pleural effusion or pneumothorax.",
      "claims": []
     },
     {
      "text": "The visualized osseous structures appear intact.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary disease.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart and lungs have XXXX XXXX in the interval. Both lungs are clear and expanded. Heart and mediastinum normal.",
   "Impression": "No active disease."
  },
  "missed": []
 },
 {
  "id": "CXR3116",
  "image": "3116_IM-1464-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Cardiomegaly.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.393,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "Patchy opacities in the right lung base.",
      "claims": [
       {
        "finding": "opacity",
        "p": 0.491,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Cardiomegaly, mild pulmonary vascular congestion.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.393,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "Right basilar atelectasis and/or infiltrate.",
      "claims": [
       {
        "finding": "atelectasis",
        "p": 0.389,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "opacity",
        "p": 0.491,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "Small bilateral pleural effusions, likely related to the patient's underlying cardiopulmonary disease.",
      "claims": [
       {
        "finding": "effusion",
        "p": 0.245,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The cardiac silhouette is enlarged. There are bibasilar airspace opacities left greater than right with small right pleural effusion. No visualized pneumothorax.",
   "Impression": "Bibasilar airspace disease left greater than right with small effusions."
  },
  "missed": []
 },
 {
  "id": "CXR696",
  "image": "696_IM-2261-1001-0002.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The lungs are clear bilaterally.",
      "claims": []
     },
     {
      "text": "Specifically, no evidence of focal consolidation, pneumothorax, or pleural effusion..",
      "claims": []
     },
     {
      "text": "Cardiomediastinal silhouette is normal in size.",
      "claims": []
     },
     {
      "text": "Visualized osseous structures of the thorax are unremarkable.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Clear lungs bilaterally.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "This study is limited secondary to patient body habitus. The lungs are clear. There is no pleural effusion or pneumothorax. The heart and mediastinum are normal. The skeletal structures are normal.",
   "Impression": "Limited study but no acute pulmonary disease identified."
  },
  "missed": []
 },
 {
  "id": "CXR2931",
  "image": "2931_IM-1334-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size within normal limits.",
      "claims": []
     },
     {
      "text": "Left basilar airspace disease.",
      "claims": [
       {
        "finding": "opacity",
        "p": 0.424,
        "doubt": false,
        "agrees": true
       }
      ]
     },
     {
      "text": "Stable appearance of the mediastinum.",
      "claims": []
     },
     {
      "text": "No pneumothorax.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Left basilar airspace disease, possibly atelectasis or infiltrate.",
      "claims": [
       {
        "finding": "atelectasis",
        "p": 0.322,
        "doubt": false,
        "agrees": true
       },
       {
        "finding": "opacity",
        "p": 0.424,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The trachea is midline. The heart size is normal. XXXX opacities are seen in the left lower lobe and left costodiaphragmatic XXXX, which could represent scarring or atelectasis. There is no pneumothorax. No acute bony abnormalities.",
   "Impression": "1. No acute cardiopulmonary abnormalities. ."
  },
  "missed": [
   "scarring"
  ]
 },
 {
  "id": "CXR2123",
  "image": "2123_IM-0748-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Lungs are clear bilaterally with no focal consolidation, pneumothorax, pleural effusion, or bullous disease.",
      "claims": []
     },
     {
      "text": "Cardiomediastinal silhouette is stable.",
      "claims": []
     },
     {
      "text": "Heart size is normal.",
      "claims": []
     },
     {
      "text": "No radiographic acute abnormality.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No radiographic acute abnormality.",
      "claims": []
     },
     {
      "text": "Stable cardiomegaly.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.427,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart is large. Pulmonary XXXX are engorged. No infiltrates. Aorta is somewhat tortuous. Degenerative disc disease is present in the thoracic spine.",
   "Impression": "Cardiomegaly and pulmonary venous hypertension"
  },
  "missed": []
 },
 {
  "id": "CXR2840",
  "image": "2840_IM-1253-1001-0002.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "Heart size appears slightly enlarged.",
      "claims": []
     },
     {
      "text": "There is left lower lobe airspace disease.",
      "claims": [
       {
        "finding": "opacity",
        "p": 0.298,
        "doubt": false,
        "agrees": false
       }
      ]
     },
     {
      "text": "Pulmonary vascularity is within normal limits.",
      "claims": []
     },
     {
      "text": "No pneumothorax or effusion.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Cardiomegaly with left lower lobe airspace disease, possibly atelectasis or pneumonia.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.3,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "atelectasis",
        "p": 0.228,
        "doubt": false,
        "agrees": false
       },
       {
        "finding": "opacity",
        "p": 0.298,
        "doubt": false,
        "agrees": false
       }
      ]
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "This study is limited by the patient body habitus. Lungs appear to be clear. There is no pleural effusion or pneumothorax. The heart and mediastinum are normal. The skeletal structures are normal.",
   "Impression": "Limited study but no evidence for acute pulmonary disease."
  },
  "missed": []
 },
 {
  "id": "CXR2615",
  "image": "2615_IM-1106-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The cardiac silhouette is enlarged.",
      "claims": []
     },
     {
      "text": "There is no focal airspace opacity.",
      "claims": []
     },
     {
      "text": "No large pleural effusion is seen.",
      "claims": []
     },
     {
      "text": "There is no pneumothorax.",
      "claims": []
     },
     {
      "text": "There are 2 calcified granulomas seen in the right lung base.",
      "claims": [
       {
        "finding": "granuloma",
        "p": 0.137,
        "doubt": true,
        "agrees": true
       }
      ]
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "Cardiomegaly.",
      "claims": [
       {
        "finding": "cardiomegaly",
        "p": 0.421,
        "doubt": false,
        "agrees": true
       }
      ]
     }
    ]
   }
  ],
  "suggest": [
   {
    "finding": "opacity",
    "p": 0.334,
    "agrees": true
   }
  ],
  "radiologist": {
   "Findings": "Moderate cardiomegaly. Mild bilateral costophrenic XXXX blunting and fissural thickening, interstitial opacities greatest in the central lungs and bases with indistinct vascular margination. Dense right lower lobe nodule and right hilar calcifications suggest a previous granulomatous process.",
   "Impression": "1. Cardiomegaly and small bilateral pleural effusions 2. Abnormal pulmonary opacities most suggestive of pulmonary edema, primary differential diagnosis atypical infection and inflammation"
  },
  "missed": [
   "edema",
   "effusion",
   "nodule"
  ]
 },
 {
  "id": "CXR1276",
  "image": "1276_IM-0184-1001.dcm.png",
  "lines": [
   {
    "label": "Findings",
    "sentences": [
     {
      "text": "The cardiomediastinal silhouette is normal in size and contour.",
      "claims": []
     },
     {
      "text": "Stable granuloma seen right middle lobe.",
      "claims": [
       {
        "finding": "granuloma",
        "p": 0.147,
        "doubt": true,
        "agrees": true
       }
      ]
     },
     {
      "text": "Lungs are otherwise clear, without evidence of acute infiltrate, effusion, or pneumothorax.",
      "claims": []
     },
     {
      "text": "Osseous structures are intact.",
      "claims": []
     }
    ]
   },
   {
    "label": "Impression",
    "sentences": [
     {
      "text": "No acute cardiopulmonary process.",
      "claims": []
     }
    ]
   }
  ],
  "suggest": [],
  "radiologist": {
   "Findings": "The heart is normal size. The mediastinum is unremarkable. There is no pleural effusion, pneumothorax, or focal airspace disease. Calcific granulomas are present in the right upper lobe. The XXXX are unremarkable.",
   "Impression": "No acute cardiopulmonary abnormality."
  },
  "missed": []
 }
];
