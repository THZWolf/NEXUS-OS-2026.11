// Copyright Epic Games, Inc. All Rights Reserved.

#include "pch.h"
#include "AntiCheatNetworkTransport.h"

FAntiCheatNetworkTransport::FAntiCheatNetworkTransport()
	: TCPClient(10, 64 * 1024)
{
	TCPClient.SetOnBufferReceivedCallback([this](void* From, char* Buffer, size_t Length) { Receive(From, Buffer, Length); });
	TCPClient.SetOnClientDisconnectedCallback([this](void* Which) { OnClientDisconnectedCallback(Which); });
	TCPClient.Open(1234);
}

void FAntiCheatNetworkTransport::Send(const EOS_AntiCheatCommon_OnClientActionRequiredCallbackInfo* Message)
{
	char Buffer[4096] = {};
	size_t BufferPos = {};

	constexpr FMessageType MessageType = FMessageType::ClientActionRequired;
	const uint32_t MessageLength = 
		sizeof(Message->ActionReasonCode) +
		sizeof(Message->ClientAction) +
		static_cast<uint32_t>(strlen(Message->ActionReasonDetailsString)) + 1;

	Write(MessageType, Buffer, BufferPos);
	Write(MessageLength, Buffer, BufferPos);
	Write(Message->ClientAction, Buffer, BufferPos);
	Write(Message->ActionReasonCode, Buffer, BufferPos);
	Write(Message->ActionReasonDetailsString, strlen(Message->ActionReasonDetailsString) + 1, Buffer, BufferPos);

	TCPClient.Send(Message->ClientHandle, &Buffer, BufferPos);
}

void FAntiCheatNetworkTransport::Send(const EOS_AntiCheatCommon_OnMessageToClientCallbackInfo* Message)
{
	char Buffer[4096] = {};
	size_t BufferPos = {};

	constexpr FMessageType MessageType = FMessageType::Opaque;
	const uint32_t MessageLength = Message->MessageDataSizeBytes;

	Write(MessageType, Buffer, BufferPos);
	Write(MessageLength, Buffer, BufferPos);
	Write(Message->MessageData, Message->MessageDataSizeBytes, Buffer, BufferPos);

	TCPClient.Send(Message->ClientHandle, Buffer, BufferPos);
}

void FAntiCheatNetworkTransport::CloseClientConnection(void* ClientHandle)
{
	ReceiveBuffers.erase(ClientHandle);
	TCPClient.CloseClientConnection(reinterpret_cast<TCPsocket>(ClientHandle));
}

bool FAntiCheatNetworkTransport::ProcessMessage(void* From, std::vector<char>& MessageBuffer)
{
	if (MessageBuffer.size() < MessageHeaderSize)
	{
		return false;
	}

	size_t Position = 0;
	char* Buffer = MessageBuffer.data();

	const FMessageType MessageType = Read<FMessageType>(Buffer, Position);
	const uint32_t MessageLength = Read<uint32_t>(Buffer, Position);

	const size_t TotalMessageSize = MessageHeaderSize + MessageLength;
	if (MessageBuffer.size() < TotalMessageSize)
	{
		return false;
	}

	if (MessageType == FMessageType::Opaque)
	{
		const char* Message = Read<char*>(Buffer, MessageLength, Position);
		OnNewMessageCallback(From, Message, MessageLength);
	}
	else if (MessageType == FMessageType::RegistrationInfo)
	{
		FRegistrationInfoMessage Message = {};
		Message.ProductUserId = Read<char*>(Buffer, strlen(Buffer + Position) + 1, Position);
		Message.EOSConnectIdTokenJWT = Read<char*>(Buffer, strlen(Buffer + Position) + 1, Position);
		Message.ClientPlatform = Read<EOS_EAntiCheatCommonClientPlatform>(Buffer, Position);
		OnNewClientCallback(From, Message);
	}

	MessageBuffer.erase(MessageBuffer.begin(), MessageBuffer.begin() + TotalMessageSize);
	return true;
}

void FAntiCheatNetworkTransport::Receive(void* From, char* Buffer, size_t Length)
{
	auto& MessageBuffer = ReceiveBuffers[From];
	MessageBuffer.insert(MessageBuffer.end(), Buffer, Buffer + Length);
	while (ProcessMessage(From, MessageBuffer))
	{
	}
}

FAntiCheatNetworkTransport& FAntiCheatNetworkTransport::GetInstance()
{
	static FAntiCheatNetworkTransport Instance;
	return Instance;
}

void FAntiCheatNetworkTransport::Update()
{
	TCPClient.Update();
}

void FAntiCheatNetworkTransport::SetOnNewMessageCallback(FOnNewMessageCallback Callback)
{
	OnNewMessageCallback = std::move(Callback);
}

void FAntiCheatNetworkTransport::SetOnNewClientCallback(FOnNewClientCallback Callback)
{
	OnNewClientCallback = std::move(Callback);
}

void FAntiCheatNetworkTransport::SetOnClientDisconnectedCallback(FOnClientDisconnectedCallback Callback)
{
	OnClientDisconnectedCallback = std::move(Callback);
}
