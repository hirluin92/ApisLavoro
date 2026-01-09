-- Script SQL per trovare prompt esistenti nel database
-- Esegui questo script per vedere quali prompt sono disponibili

-- Trova i primi 10 prompt con le loro versioni
SELECT TOP 10
    p.Id as PromptId,
    p.Name as PromptName,
    p.Description,
    pv.Version,
    pv.LlmModel,
    pv.IsCurrentVersion,
    COUNT(pm.Id) as MessageCount,
    p.CreatedAt
FROM Prompts p
LEFT JOIN PromptVersions pv ON p.Id = pv.PromptId
LEFT JOIN PromptMessages pm ON pv.Id = pm.PromptVersionId
GROUP BY p.Id, p.Name, p.Description, pv.Version, pv.LlmModel, pv.IsCurrentVersion, p.CreatedAt
ORDER BY p.CreatedAt DESC;

-- Trova solo i prompt OPENAI con versione corrente
SELECT TOP 10
    p.Id as PromptId,
    p.Name as PromptName,
    pv.Version,
    COUNT(pm.Id) as MessageCount
FROM Prompts p
INNER JOIN PromptVersions pv ON p.Id = pv.PromptId AND pv.IsCurrentVersion = 1
INNER JOIN PromptMessages pm ON pv.Id = pm.PromptVersionId
WHERE pv.LlmModel = 'OPENAI'
GROUP BY p.Id, p.Name, pv.Version
ORDER BY p.CreatedAt DESC;







