-- Script SQL per creare un prompt di test
-- Esegui questo script nel database per creare il prompt necessario per i test

-- Assicurati che esista un prompt con questo ID
IF NOT EXISTS (SELECT 1 FROM Prompts WHERE Id = '14584bb1-4e16-4363-9d72-4d0ba6b577e0')
BEGIN
    INSERT INTO Prompts (Id, Name, Description, CreatedAt, UpdatedAt)
    VALUES ('14584bb1-4e16-4363-9d72-4d0ba6b577e0', 'Test Prompt', 'Prompt per test di integrazione', GETUTCDATE(), GETUTCDATE());
END

-- Inserisci una versione del prompt
IF NOT EXISTS (SELECT 1 FROM PromptVersions WHERE PromptId = '14584bb1-4e16-4363-9d72-4d0ba6b577e0' AND Version = '1.0')
BEGIN
    DECLARE @PromptVersionId UNIQUEIDENTIFIER = NEWID();
    
    INSERT INTO PromptVersions (Id, PromptId, Version, LlmModel, CreatedAt, IsCurrentVersion)
    VALUES (@PromptVersionId, '14584bb1-4e16-4363-9d72-4d0ba6b577e0', '1.0', 'OPENAI', GETUTCDATE(), 1);
    
    -- Inserisci messaggi del prompt
    INSERT INTO PromptMessages (Id, PromptVersionId, Role, Content, Section, CreatedAt)
    VALUES 
        (NEWID(), @PromptVersionId, 'system', 'You are a helpful assistant', 'SYSTEM', GETUTCDATE()),
        (NEWID(), @PromptVersionId, 'user', 'Answer: {{question}}', 'USER', GETUTCDATE());
END

-- Verifica che il prompt sia stato creato
SELECT 
    p.Id as PromptId,
    p.Name,
    pv.Version,
    pv.LlmModel,
    pv.IsCurrentVersion,
    COUNT(pm.Id) as MessageCount
FROM Prompts p
LEFT JOIN PromptVersions pv ON p.Id = pv.PromptId
LEFT JOIN PromptMessages pm ON pv.Id = pm.PromptVersionId
WHERE p.Id = '14584bb1-4e16-4363-9d72-4d0ba6b577e0'
GROUP BY p.Id, p.Name, pv.Version, pv.LlmModel, pv.IsCurrentVersion;







